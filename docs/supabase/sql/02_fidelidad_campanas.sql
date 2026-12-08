-- Catta Nails 29 · Fidelidad (sellos y referidas), listas de clientas, campañas, recuperación de desertoras y cancelación por calamidad.
-- Migración solo aditiva: no borra datos. Todo se usa a través de funciones SECURITY DEFINER (RLS sin políticas).

-- ---------- columnas nuevas ----------
alter table customers add column if not exists ref_code text unique;
alter table customers add column if not exists card_token text unique;
alter table customers add column if not exists referred_by uuid references customers(id) on delete set null;
alter table customers add column if not exists promo_optout boolean not null default false;

create table if not exists loyalty_events(
  id uuid primary key default gen_random_uuid(),
  customer_id uuid not null references customers(id) on delete cascade,
  kind text not null check (kind in ('visita','referido','ajuste','canje')),
  points int not null,
  appointment_id uuid references appointments(id) on delete set null,
  referred_id uuid references customers(id) on delete set null,
  note text,
  created_at timestamptz not null default now());
create unique index if not exists loyalty_visita_uq on loyalty_events(appointment_id) where kind='visita';
create unique index if not exists loyalty_referido_uq on loyalty_events(referred_id) where kind='referido';
create index if not exists loyalty_customer_idx on loyalty_events(customer_id);
alter table loyalty_events enable row level security;

create table if not exists campaigns(
  id uuid primary key default gen_random_uuid(),
  name text not null check (char_length(name) between 2 and 80),
  segments text[] not null default '{}',
  body text not null,
  offer text,
  valid_until date,
  kind text not null default 'manual' check (kind in ('manual','automatica')),
  total int not null default 0,
  created_at timestamptz not null default now());
alter table campaigns enable row level security;
alter table wa_outbox add column if not exists campaign_id uuid references campaigns(id) on delete set null;
alter table wa_outbox add column if not exists customer_id uuid references customers(id) on delete set null;

-- ---------- utilidades ----------
create or replace function make_ref_code(p_name text) returns text language plpgsql volatile set search_path=public, extensions as $$
declare b text; c text; i int := 0; begin
  b := upper(regexp_replace(translate(split_part(btrim(coalesce(p_name,'')),' ',1),'áéíóúüñÁÉÍÓÚÜÑ','aeiouunAEIOUUN'),'[^A-Za-z]','','g'));
  b := left(coalesce(nullif(b,''),'CATTA'),6);
  loop c := b || lpad((floor(random()*900)+100)::int::text,3,'0'); i := i+1;
    exit when not exists (select 1 from customers where ref_code=c) or i>20; end loop;
  return c; end $$;

create or replace function customers_codes() returns trigger language plpgsql set search_path=public, extensions as $$
begin
  if new.ref_code is null then new.ref_code := make_ref_code(new.full_name); end if;
  if new.card_token is null then new.card_token := encode(gen_random_bytes(16),'hex'); end if;
  return new; end $$;
drop trigger if exists customers_codes on customers;
create trigger customers_codes before insert or update on customers for each row execute function customers_codes();
update customers set ref_code = ref_code where ref_code is null or card_token is null;

create or replace function fid_cfg() returns jsonb language sql stable security definer set search_path=public as $$
  select '{"activo":true,"meta":5,"premio":"un detalle de Pilar en tu próxima cita","referidos":true}'::jsonb || coalesce((select value from content where key='fid.config'),'{}'::jsonb) $$;
create or replace function seg_cfg() returns jsonb language sql stable security definer set search_path=public as $$
  select '{"recurrente_dias":40,"desertora_dias":75}'::jsonb || coalesce((select value from content where key='seg.config'),'{}'::jsonb) $$;
create or replace function auto_cfg() returns jsonb language sql stable security definer set search_path=public as $$
  select '{"activo":false,"oferta":"un 10 % de descuento en tu próxima cita","por_dia":15}'::jsonb || coalesce((select value from content where key='auto.desertoras'),'{}'::jsonb) $$;

create or replace function cust_stamps(p_c uuid) returns int language sql stable security definer set search_path=public as $$
  select coalesce(sum(points),0)::int from loyalty_events where customer_id=p_c $$;

-- lista a la que pertenece cada clienta (una sola, por prioridad)
create or replace function customer_segment(p_c uuid) returns text language plpgsql stable security definer set search_path=public as $$
declare v int; u timestamptz; nx boolean; cfg jsonb := seg_cfg(); begin
  select count(*), max(starts_at) into v, u from appointments where customer_id=p_c and status='completada';
  nx := exists(select 1 from appointments where customer_id=p_c and status in ('pendiente','confirmada') and starts_at>now());
  if v = 0 then return case when nx then 'nueva' else 'sin_visitas' end; end if;
  if nx then return case when v>=2 then 'recurrente' else 'nueva' end; end if;
  if u < now() - make_interval(days=>(cfg->>'desertora_dias')::int) then return 'desertora'; end if;
  if u < now() - make_interval(days=>(cfg->>'recurrente_dias')::int) then return 'por_volver'; end if;
  return case when v>=2 then 'recurrente' else 'nueva' end; end $$;

create or replace function cust_vars(p_c uuid) returns jsonb language plpgsql stable security definer set search_path=public as $$
declare c customers; f jsonb := fid_cfg(); begin select * into c from customers where id=p_c;
  return jsonb_build_object('nombre',split_part(c.full_name,' ',1),'web',web_url(),'tarjeta',web_url()||'/tarjeta#t='||c.card_token,
    'ref',web_url()||'/r/'||c.ref_code,'codigo_ref',c.ref_code,'sellos',cust_stamps(p_c),'meta',f->>'meta','premio',f->>'premio'); end $$;

-- plantillas por defecto ampliadas (se pueden cambiar desde el panel)
create or replace function tpl(p_kind text, p_vars jsonb) returns text language plpgsql stable security definer set search_path=public as $$
declare t text; k text; begin
  select value->>p_kind into t from content where key = 'wa.templates';
  if t is null then t := case p_kind
    when 'confirmacion' then 'Hola {nombre}, soy Pilar de Catta Nails 29. Tu cita de {servicio} quedó reservada para el {fecha} a las {hora} (código {codigo}). Te pido llegar puntual: trabajo con horarios justos y si llegas tarde puede que no pueda atenderte. Si necesitas cancelar: {enlace}'
    when 'recordatorio' then 'Hola {nombre} 😊 Te recuerdo tu cita de {servicio} mañana {fecha} a las {hora} en Catta Nails 29. ¿Me confirmas que vienes? Respóndeme SÍ. Recuerda llegar a tu hora. Si no puedes venir, cancélala aquí para liberar la hora: {enlace}'
    when 'gracias' then 'Gracias por venir, {nombre} 💖 Si te gustaron tus uñas, me ayudarías mucho dejando tu opinión en Google o etiquetándome en Instagram @catta_nails29.'
    when 'vuelve' then 'Hola {nombre}, ya va tocando volver a hacerte las uñas 💅 Reserva tu hora aquí: {web}/reservar'
    when 'curso' then 'Hola {nombre}, soy Pilar de Catta Nails 29. Recibí tu solicitud para el curso de uñas. Te escribo para contarte fechas, duración y precio. ¿Cuándo te viene bien hablar?'
    when 'lista' then 'Hola {nombre}, soy Pilar de Catta Nails 29. Te apunté a la lista del curso: te aviso en cuanto abra el próximo grupo.'
    when 'sello' then 'Gracias por venir, {nombre} 💖 Sumaste un sello en tu tarjeta Catta: llevas {sellos} de {meta} y al completarla te llevas {premio}. Mírala aquí: {tarjeta} Y si te gustaron tus uñas, me ayudas mucho con tu opinión en Google o etiquetándome en Instagram @catta_nails29.'
    when 'premio' then '¡{nombre}, completaste tu tarjeta Catta! 🎉 Te has ganado {premio}. Díselo a Pilar en tu próxima cita. Reserva aquí: {web}/reservar'
    when 'referido' then 'Hola {nombre}, {amiga} vino al salón con tu enlace. ¡Sumaste un sello! Llevas {sellos} de {meta}. Tu tarjeta: {tarjeta}'
    when 'tarjeta' then 'Hola {nombre}, esta es tu tarjeta Catta: {tarjeta} Cada cita suma un sello y al llegar a {meta} te llevas {premio}. Si una amiga reserva con tu enlace {ref} y viene, sumas otro sello.'
    when 'canje' then 'Hola {nombre}, ya disfrutaste tu premio de la tarjeta Catta. ¡Empiezas una nueva! Gracias por confiar en mí 💖'
    when 'aviso' then 'Hola {nombre}, soy Pilar de Catta Nails 29. Lo siento mucho: por {motivo} no puedo atenderte en tu cita de {servicio} del {fecha} a las {hora}. Elige otra hora aquí y te la guardo con prioridad: {web}/reservar o respóndeme y te busco hueco.'
    when 'recupera' then 'Hola {nombre}, soy Pilar de Catta Nails 29. Hace tiempo que no te veo y te echo de menos en el salón 💅 Para que vuelvas te regalo {oferta}. Reserva aquí: {web}/reservar'
    else '' end; end if;
  for k in select jsonb_object_keys(p_vars) loop t := replace(t, '{'||k||'}', coalesce(p_vars->>k,'')); end loop;
  return t; end $$;

create or replace function fill(t text, v jsonb) returns text language plpgsql immutable as $$
declare k text; begin if t is null then return null; end if;
  for k in select jsonb_object_keys(v) loop t := replace(t,'{'||k||'}',coalesce(v->>k,'')); end loop; return t; end $$;

create or replace function promo_footer(t text) returns text language sql immutable as $$
  select case when t ilike '%BAJA%' then t else t || E'\n\nSi prefieres no recibir promociones, respóndeme BAJA.' end $$;

create or replace function queue_msg(p_kind text, p_c uuid, p_vars jsonb, p_appt uuid default null, p_when timestamptz default now(), p_body text default null, p_campaign uuid default null)
returns void language plpgsql security definer set search_path=public as $$
declare c customers; begin select * into c from customers where id=p_c; if c.phone is null then return; end if;
  insert into wa_outbox(kind,to_phone,to_name,body,params,appointment_id,send_at,customer_id,campaign_id)
  values (p_kind,c.phone,c.full_name,coalesce(p_body,tpl(p_kind,p_vars)),p_vars,p_appt,p_when,p_c,p_campaign); end $$;

-- ---------- sellos automáticos al marcar una cita como completada ----------
create or replace function loyalty_on_status() returns trigger language plpgsql security definer set search_path=public as $$
declare f jsonb := fid_cfg(); n int; v jsonb; c customers; meta int; begin
  if tg_op='UPDATE' and old.status='completada' and new.status<>'completada' then
    delete from loyalty_events where appointment_id=new.id and kind='visita'; return new; end if;
  if new.status<>'completada' or (tg_op='UPDATE' and old.status='completada') or not (f->>'activo')::boolean then return new; end if;
  meta := (f->>'meta')::int;
  insert into loyalty_events(customer_id,kind,points,appointment_id) values (new.customer_id,'visita',1,new.id) on conflict do nothing;
  get diagnostics n = row_count;
  if n>0 then v := cust_vars(new.customer_id);
    perform queue_msg(case when (v->>'sellos')::int >= meta then 'premio' else 'sello' end, new.customer_id, v, new.id, now()+interval '2 hours'); end if;
  select * into c from customers where id=new.customer_id;
  if c.referred_by is not null and coalesce((f->>'referidos')::boolean,true) then
    insert into loyalty_events(customer_id,kind,points,referred_id,note) values (c.referred_by,'referido',1,c.id,'Referida: '||c.full_name) on conflict do nothing;
    get diagnostics n = row_count;
    if n>0 then v := cust_vars(c.referred_by) || jsonb_build_object('amiga',split_part(c.full_name,' ',1));
      perform queue_msg(case when (v->>'sellos')::int >= meta then 'premio' else 'referido' end, c.referred_by, v, null, now()); end if;
  end if;
  return new; end $$;
drop trigger if exists loyalty_on_status on appointments;
create trigger loyalty_on_status after insert or update of status on appointments for each row execute function loyalty_on_status();

-- ---------- reservas web con enlace de referida ----------
create or replace function catta_book(p jsonb) returns jsonb language plpgsql security definer set search_path=public, extensions as $$
declare o settings; s services; v_date date; v_time time; st timestamptz; en timestamptz; v_name text; v_phone text; v_cust uuid; v_code text; v_token text; v_appt uuid; v_ref uuid;
begin
  select * into o from settings; if not o.booking_enabled then return jsonb_build_object('ok',false,'error','closed'); end if;
  begin v_date := (p->>'date')::date; v_time := (p->>'time')::time; exception when others then return jsonb_build_object('ok',false,'error','bad_input'); end;
  v_name := btrim(coalesce(p->>'name',''));
  if char_length(v_name) < 2 or char_length(v_name) > 80 then return jsonb_build_object('ok',false,'error','bad_name'); end if;
  v_phone := norm_phone(p->>'phone'); if v_phone is null then return jsonb_build_object('ok',false,'error','bad_phone'); end if;
  if coalesce((p->>'consent')::boolean,false) is not true then return jsonb_build_object('ok',false,'error','no_consent'); end if;
  begin select * into s from services where id=(p->>'service_id')::uuid and active; exception when others then return jsonb_build_object('ok',false,'error','bad_service'); end;
  if s.id is null then return jsonb_build_object('ok',false,'error','bad_service'); end if;
  if not (catta_slots(s.id, v_date) ? to_char(v_time,'HH24:MI')) then return jsonb_build_object('ok',false,'error','slot_unavailable'); end if;
  insert into customers(full_name,phone,consent_at) values (v_name,v_phone,now())
    on conflict (phone) do update set full_name=excluded.full_name, consent_at=coalesce(customers.consent_at,now()) returning id into v_cust;
  if (select count(*) from appointments where customer_id=v_cust and created_at > now()-interval '1 hour') >= 3 then return jsonb_build_object('ok',false,'error','too_many'); end if;
  if (select count(*) from appointments where customer_id=v_cust and status in ('pendiente','confirmada') and starts_at > now()) >= 2 then return jsonb_build_object('ok',false,'error','limit_active'); end if;
  -- referida: solo cuenta para clientas nuevas (sin citas completadas) y con un código de otra persona
  if nullif(btrim(coalesce(p->>'ref','')),'') is not null then
    select id into v_ref from customers where ref_code=upper(btrim(p->>'ref')) and id<>v_cust;
    if v_ref is not null and not exists(select 1 from appointments where customer_id=v_cust and status='completada') then
      update customers set referred_by=v_ref where id=v_cust and referred_by is null; end if;
  end if;
  st := (v_date + v_time) at time zone o.timezone; en := st + make_interval(mins=>s.duration_min);
  v_code := new_code(); v_token := encode(gen_random_bytes(18),'hex');
  begin
    insert into appointments(customer_id,service_id,service_name,starts_at,ends_at,blocked_until,status,source,price,public_code,token_hash,note,consent)
    values (v_cust,s.id,s.name,st,en,en,'confirmada','web',s.price,v_code,encode(sha256(convert_to(v_token,'utf8')),'hex'),nullif(left(btrim(coalesce(p->>'note','')),400),''),
      jsonb_build_object('policy_version',left(coalesce(p->>'policy_version',''),30),'text',left(coalesce(p->>'consent_text',''),400),'first_time',left(coalesce(p->>'first_time',''),30),'ref',left(coalesce(p->>'ref',''),20),'at',now()))
    returning id into v_appt;
  exception when exclusion_violation then return jsonb_build_object('ok',false,'error','slot_unavailable'); end;
  perform queue_appt_msgs(v_appt, v_token);
  return jsonb_build_object('ok',true,'code',v_code,'token',v_token,'service',s.name,'date',to_char(v_date,'YYYY-MM-DD'),'time',to_char(v_time,'HH24:MI'),'duration',s.duration_min,
    'card',web_url()||'/tarjeta#t='||(select card_token from customers where id=v_cust));
end $$;

-- ---------- tarjeta virtual pública (solo con el token secreto de cada clienta) ----------
create or replace function catta_card(p_token text) returns jsonb language plpgsql stable security definer set search_path=public as $$
declare c customers; f jsonb := fid_cfg(); begin
  if coalesce(p_token,'') !~ '^[0-9a-f]{32}$' then return jsonb_build_object('ok',false,'error','not_found'); end if;
  select * into c from customers where card_token=p_token; if not found then return jsonb_build_object('ok',false,'error','not_found'); end if;
  return jsonb_build_object('ok',true,'activo',(f->>'activo')::boolean,'nombre',split_part(c.full_name,' ',1),'sellos',cust_stamps(c.id),'meta',(f->>'meta')::int,'premio',f->>'premio',
    'referidos',(f->>'referidos')::boolean,'codigo',c.ref_code,'enlace',web_url()||'/r/'||c.ref_code,
    'visitas',(select count(*) from loyalty_events where customer_id=c.id and kind='visita'),
    'amigas',(select count(*) from loyalty_events where customer_id=c.id and kind='referido'),
    'canjes',(select count(*) from loyalty_events where customer_id=c.id and kind='canje'),
    'proxima',(select to_char(min(starts_at) at time zone (select timezone from settings),'YYYY-MM-DD HH24:MI') from appointments where customer_id=c.id and status='confirmada' and starts_at>now())); end $$;

-- ---------- panel: clientas con lista, sellos y códigos ----------
drop function if exists adm_customers(text);
create or replace function adm_customers(p_q text default '', p_seg text default null) returns jsonb language plpgsql stable security definer set search_path=public as $$
begin perform must_admin();
  return (select coalesce(jsonb_agg(x order by x->>'ultima' desc nulls last),'[]') from (
    select jsonb_build_object('id',c.id,'nombre',c.full_name,'telefono',c.phone,'notas',c.notes,'no_show',c.no_show_count,
      'visitas',(select count(*) from appointments a where a.customer_id=c.id and a.status='completada'),
      'gastado',(select coalesce(sum(p.amount),0) from payments p join appointments a on a.id=p.appointment_id where a.customer_id=c.id),
      'ultima',(select max(starts_at) from appointments a where a.customer_id=c.id and a.status='completada'),
      'proxima',(select min(starts_at) from appointments a where a.customer_id=c.id and a.status='confirmada' and a.starts_at>now()),
      'lista',customer_segment(c.id),'sellos',cust_stamps(c.id),'codigo',c.ref_code,'tarjeta',web_url()||'/tarjeta#t='||c.card_token,'ref',web_url()||'/r/'||c.ref_code,
      'sin_promos',c.promo_optout,'referida_por',(select full_name from customers r where r.id=c.referred_by),
      'amigas',(select count(*) from loyalty_events l where l.customer_id=c.id and l.kind='referido')) x
    from customers c where (coalesce(p_q,'') = '' or c.full_name ilike '%'||p_q||'%' or c.phone like '%'||regexp_replace(p_q,'[^0-9]','','g')||'%')
      and (p_seg is null or p_seg='' or customer_segment(c.id)=p_seg) limit 500) q); end $$;

create or replace function adm_segments() returns jsonb language plpgsql stable security definer set search_path=public as $$
begin perform must_admin();
  return jsonb_build_object('cfg',seg_cfg(),'fid',fid_cfg(),'auto',auto_cfg(),'listas',
    (select coalesce(jsonb_object_agg(s,n),'{}') from (select customer_segment(id) s, count(*) n from customers group by 1) q),
    'sin_promos',(select count(*) from customers where promo_optout),
    'premios_listos',(select count(*) from customers c where cust_stamps(c.id) >= (fid_cfg()->>'meta')::int)); end $$;

-- ---------- panel: tarjeta de fidelidad ----------
create or replace function adm_loyalty(p_action text, p jsonb) returns jsonb language plpgsql security definer set search_path=public as $$
declare cid uuid; f jsonb := fid_cfg(); begin perform must_admin();
  begin cid := (p->>'customer_id')::uuid; exception when others then return jsonb_build_object('ok',false,'error','not_found'); end;
  if not exists(select 1 from customers where id=cid) then return jsonb_build_object('ok',false,'error','not_found'); end if;
  if p_action='ajuste' then
    insert into loyalty_events(customer_id,kind,points,note) values (cid,'ajuste',greatest(-5,least(5,coalesce((p->>'points')::int,1))),left(coalesce(nullif(p->>'note',''),'Ajuste manual'),200));
  elsif p_action='canje' then
    if cust_stamps(cid) < (f->>'meta')::int then return jsonb_build_object('ok',false,'error','faltan_sellos'); end if;
    insert into loyalty_events(customer_id,kind,points,note) values (cid,'canje',-((f->>'meta')::int),left(coalesce(nullif(p->>'note',''),f->>'premio'),200));
    perform queue_msg('canje',cid,cust_vars(cid));
  elsif p_action='enviar' then perform queue_msg('tarjeta',cid,cust_vars(cid));
  elsif p_action='promos' then update customers set promo_optout = not coalesce((p->>'on')::boolean,true) where id=cid;
  end if;
  if p_action<>'ver' then perform log('fidelidad_'||p_action,'customer',cid::text,p); end if;
  return jsonb_build_object('ok',true,'sellos',cust_stamps(cid),'historial',(select coalesce(jsonb_agg(jsonb_build_object('tipo',kind,'puntos',points,'nota',note,'fecha',to_char(created_at,'YYYY-MM-DD')) order by created_at desc),'[]') from loyalty_events where customer_id=cid)); end $$;

-- ---------- panel: campañas por lista ----------
create or replace function adm_campaign(p_action text, p jsonb) returns jsonb language plpgsql security definer set search_path=public as $$
declare segs text[]; cid uuid; n int := 0; r record; v jsonb; begin perform must_admin();
  if p_action in ('preview','create') then
    segs := array(select jsonb_array_elements_text(coalesce(p->'segments','[]'::jsonb)));
    if p_action='preview' then
      return jsonb_build_object('ok',true,'total',(select count(*) from customers c where not c.promo_optout and ('todas'=any(segs) or customer_segment(c.id)=any(segs))),
        'muestra',(select coalesce(jsonb_agg(full_name),'[]') from (select full_name from customers c where not c.promo_optout and ('todas'=any(segs) or customer_segment(c.id)=any(segs)) limit 8) q)); end if;
    if char_length(btrim(coalesce(p->>'body',''))) < 10 or cardinality(segs)=0 then return jsonb_build_object('ok',false,'error','bad_input'); end if;
    insert into campaigns(name,segments,body,offer,valid_until) values (left(btrim(coalesce(nullif(p->>'name',''),'Campaña')),80),segs,left(p->>'body',900),left(p->>'offer',200),nullif(p->>'valid_until','')::date) returning id into cid;
    for r in select c.id from customers c where not c.promo_optout and ('todas'=any(segs) or customer_segment(c.id)=any(segs)) loop
      v := cust_vars(r.id) || jsonb_build_object('oferta',coalesce(p->>'offer',''),'hasta',coalesce(to_char(nullif(p->>'valid_until','')::date,'DD/MM'),''));
      perform queue_msg('campana', r.id, v, null, coalesce(nullif(p->>'send_at','')::timestamptz, now()), promo_footer(fill(left(p->>'body',900), v)), cid);
      n := n+1; end loop;
    update campaigns set total=n where id=cid;
    perform log('campana','campaign',cid::text,jsonb_build_object('total',n,'listas',segs));
    return jsonb_build_object('ok',true,'id',cid,'total',n);
  elsif p_action='cancel' then
    update wa_outbox set status='anulado' where campaign_id=(p->>'id')::uuid and status in ('pendiente','error'); get diagnostics n = row_count;
    return jsonb_build_object('ok',true,'anulados',n);
  end if;
  return jsonb_build_object('ok',true,'campanas',(select coalesce(jsonb_agg(jsonb_build_object('id',id,'nombre',name,'listas',segments,'oferta',offer,'hasta',valid_until,'tipo',kind,'total',total,
      'enviados',(select count(*) from wa_outbox w where w.campaign_id=k.id and w.status in ('enviado','manual')),
      'pendientes',(select count(*) from wa_outbox w where w.campaign_id=k.id and w.status in ('pendiente','error')),
      'volvieron',(select count(distinct a.customer_id) from appointments a where a.created_at>k.created_at and a.status<>'cancelada' and a.customer_id in (select w.customer_id from wa_outbox w where w.campaign_id=k.id)),
      'fecha',to_char(created_at,'YYYY-MM-DD')) order by created_at desc),'[]') from (select * from campaigns order by created_at desc limit 30) k)); end $$;

-- ---------- recuperación automática de desertoras (una vez al día) ----------
create or replace function queue_winback() returns int language plpgsql security definer set search_path=public as $$
declare a jsonb := auto_cfg(); r record; n int := 0; v jsonb; begin
  if not coalesce((a->>'activo')::boolean,false) then return 0; end if;
  for r in select c.id from customers c where not c.promo_optout and customer_segment(c.id)='desertora'
      and not exists(select 1 from wa_outbox w where w.customer_id=c.id and w.kind='recupera' and w.created_at > now()-interval '90 days')
      limit coalesce((a->>'por_dia')::int,15) loop
    v := cust_vars(r.id) || jsonb_build_object('oferta',a->>'oferta');
    perform queue_msg('recupera', r.id, v, null, now(), promo_footer(coalesce(fill(nullif(a->>'texto',''), v), tpl('recupera',v))), null);
    n := n+1; end loop;
  return n; end $$;

-- ---------- calamidad: cancelar varias citas y avisar a todas ----------
create or replace function adm_calamity(p_action text, p jsonb) returns jsonb language plpgsql security definer set search_path=public as $$
declare o settings; f timestamptz; t timestamptz; r record; n int := 0; v jsonb; begin perform must_admin(); select * into o from settings;
  begin f := ((p->>'from_date')::date + coalesce(nullif(p->>'from_time',''),'00:00')::time) at time zone o.timezone;
        t := ((p->>'to_date')::date + coalesce(nullif(p->>'to_time',''),'23:59')::time) at time zone o.timezone;
  exception when others then return jsonb_build_object('ok',false,'error','bad_input'); end;
  if t <= f then return jsonb_build_object('ok',false,'error','bad_input'); end if;
  if p_action='run' then
    for r in select a.* from appointments a where a.status in ('pendiente','confirmada') and a.starts_at < t and a.ends_at > f order by a.starts_at loop
      update appointments set status='cancelada', cancel_reason='calamidad: '||left(coalesce(p->>'reason',''),150) where id=r.id;
      update wa_outbox set status='anulado' where appointment_id=r.id and status='pendiente';
      v := cust_vars(r.customer_id) || jsonb_build_object('servicio',r.service_name,'fecha',to_char(r.starts_at at time zone o.timezone,'DD/MM'),'hora',to_char(r.starts_at at time zone o.timezone,'HH24:MI'),'motivo',coalesce(nullif(p->>'reason',''),'un imprevisto'));
      perform queue_msg('aviso', r.customer_id, v, r.id, now(), fill(nullif(p->>'message',''), v));
      n := n+1; end loop;
    if coalesce((p->>'block')::boolean,true) then insert into time_off(starts_at,ends_at,reason) values (f,t,left('Calamidad: '||coalesce(p->>'reason',''),200)); end if;
    perform log('calamidad','appointment',null,p||jsonb_build_object('canceladas',n));
    return jsonb_build_object('ok',true,'canceladas',n); end if;
  return jsonb_build_object('ok',true,'citas',(select coalesce(jsonb_agg(jsonb_build_object('id',a.id,'nombre',c.full_name,'servicio',a.service_name,
     'fecha',to_char(a.starts_at at time zone o.timezone,'YYYY-MM-DD'),'hora',to_char(a.starts_at at time zone o.timezone,'HH24:MI')) order by a.starts_at),'[]')
     from appointments a join customers c on c.id=a.customer_id where a.status in ('pendiente','confirmada') and a.starts_at < t and a.ends_at > f)); end $$;

-- con la tarjeta activa, el mensaje del sello ya incluye el «gracias»: no se manda doble
create or replace function adm_set_status(p_id uuid, p_status text, p_amount numeric default null, p_method text default 'efectivo') returns jsonb language plpgsql security definer set search_path=public as $$
declare a appointments; c customers; v jsonb; begin perform must_admin();
  if p_status not in ('confirmada','completada','cancelada','no_show') then return jsonb_build_object('ok',false,'error','bad_status'); end if;
  select * into a from appointments where id=p_id for update; if not found then return jsonb_build_object('ok',false,'error','not_found'); end if;
  begin update appointments set status=p_status, cancel_reason=case when p_status='cancelada' then 'salon' else cancel_reason end where id=p_id;
  exception when exclusion_violation then return jsonb_build_object('ok',false,'error','slot_unavailable'); end;
  if p_status in ('cancelada','no_show') then update wa_outbox set status='anulado' where appointment_id=p_id and status='pendiente'; end if;
  if p_status='no_show' then update customers set no_show_count=no_show_count+1 where id=a.customer_id; end if;
  if p_status='completada' then
    if coalesce(p_amount,0) > 0 then insert into payments(appointment_id,category,amount,method,concept) values (p_id,'salon',p_amount,coalesce(nullif(p_method,''),'efectivo'),a.service_name); end if;
    select * into c from customers where id=a.customer_id;
    v := jsonb_build_object('nombre',split_part(c.full_name,' ',1),'web',web_url());
    if not coalesce((fid_cfg()->>'activo')::boolean,false) then
      insert into wa_outbox(kind,to_phone,to_name,body,params,appointment_id,send_at,customer_id) values ('gracias',c.phone,c.full_name,tpl('gracias',v),v,p_id,now()+interval '2 hours',c.id); end if;
    if not exists (select 1 from appointments x where x.customer_id=a.customer_id and x.id<>a.id and x.status in ('pendiente','confirmada') and x.starts_at>now()) then
      insert into wa_outbox(kind,to_phone,to_name,body,params,appointment_id,send_at,customer_id) values ('vuelve',c.phone,c.full_name,tpl('vuelve',v),v,p_id,a.starts_at+interval '28 days',c.id); end if;
  end if;
  perform log('estado_cita','appointment',p_id::text,jsonb_build_object('estado',p_status,'importe',p_amount));
  return jsonb_build_object('ok',true); end $$;

-- permisos: solo usuarios con sesión (y dentro, must_admin) o público donde toca
revoke all on function adm_customers(text,text), adm_segments(), adm_loyalty(text,jsonb), adm_campaign(text,jsonb), adm_calamity(text,jsonb) from public, anon;
grant execute on function adm_customers(text,text), adm_segments(), adm_loyalty(text,jsonb), adm_campaign(text,jsonb), adm_calamity(text,jsonb) to authenticated;
grant execute on function catta_card(text), catta_book(jsonb) to anon, authenticated;
revoke all on function queue_msg(text,uuid,jsonb,uuid,timestamptz,text,uuid), cust_vars(uuid), make_ref_code(text), queue_winback() from public, anon, authenticated;
revoke all on function customer_segment(uuid), cust_stamps(uuid), fid_cfg(), seg_cfg(), auto_cfg() from public, anon;

select cron.schedule('catta-recupera-desertoras','0 9 * * *','select public.queue_winback()');

-- permisos finales (aplicados aparte)
revoke all on function loyalty_on_status(), customers_codes() from public, anon, authenticated;
alter function fill(text, jsonb) set search_path = public;
alter function promo_footer(text) set search_path = public;
