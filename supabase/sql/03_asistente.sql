-- Asistente de chat (solo tablas y funciones NUEVAS; no se modifica nada existente)
create table if not exists chat_msgs(
  id bigserial primary key, sid text not null, ip text, role text not null check (role in ('user','bot')),
  body text not null, meta jsonb not null default '{}', created_at timestamptz not null default now());
create index if not exists chat_msgs_sid on chat_msgs(sid, created_at);
create index if not exists chat_msgs_t on chat_msgs(created_at);
create table if not exists chat_usage(
  day date primary key, calls int not null default 0, tin int not null default 0, tout int not null default 0, rules int not null default 0);
alter table chat_msgs enable row level security; alter table chat_usage enable row level security;

create or replace function adm_chat_sessions(p_limit int default 60) returns jsonb
language plpgsql stable security definer set search_path=public as $$
begin perform must_admin();
  return coalesce((select jsonb_agg(x order by x->>'ultimo' desc) from (
    select jsonb_build_object('sid',sid,'inicio',min(created_at),'ultimo',max(created_at),'n',count(*),
      'wa',bool_or(meta->>'wa'='1'),'reserva',bool_or(meta->>'book'='1'),'curso',bool_or(meta->>'curso'='1'),
      'primera',(array_agg(body order by created_at) filter (where role='user'))[1]) x
    from chat_msgs where created_at > now()-interval '90 days' group by sid order by max(created_at) desc limit greatest(1,least(p_limit,200))) q),'[]'::jsonb); end $$;

create or replace function adm_chat_thread(p_sid text) returns jsonb
language plpgsql stable security definer set search_path=public as $$
begin perform must_admin();
  return coalesce((select jsonb_agg(jsonb_build_object('role',role,'body',body,'at',created_at,'meta',meta) order by created_at) from chat_msgs where sid=p_sid),'[]'::jsonb); end $$;

create or replace function adm_chat_usage() returns jsonb
language plpgsql stable security definer set search_path=public as $$
begin perform must_admin();
  return jsonb_build_object(
    'hoy',(select to_jsonb(u) from chat_usage u where day=(now() at time zone 'Europe/Madrid')::date),
    'mes',(select jsonb_build_object('calls',coalesce(sum(calls),0),'tin',coalesce(sum(tin),0),'tout',coalesce(sum(tout),0),'rules',coalesce(sum(rules),0)) from chat_usage where day>=current_date-30),
    'chats30',(select count(distinct sid) from chat_msgs where created_at>now()-interval '30 days'),
    'wa30',(select count(distinct sid) from chat_msgs where meta->>'wa'='1' and created_at>now()-interval '30 days'),
    'reservas30',(select count(distinct sid) from chat_msgs where meta->>'book'='1' and created_at>now()-interval '30 days')); end $$;

-- el cliente marca en su chat que reservó / pidió curso / fue a WhatsApp (solo cuenta, sin datos)
create or replace function catta_chat_event(p_sid text, p_ev text) returns void
language plpgsql security definer set search_path=public as $$
begin
  if p_ev not in ('book','curso','wa') or p_sid is null or length(p_sid)>60 then return; end if;
  insert into chat_msgs(sid,role,body,meta) values (p_sid,'bot','['||p_ev||']',jsonb_build_object(p_ev,'1'));
end $$;
revoke all on function adm_chat_sessions(int), adm_chat_thread(text), adm_chat_usage() from public, anon;
grant execute on function adm_chat_sessions(int), adm_chat_thread(text), adm_chat_usage() to authenticated;
grant execute on function catta_chat_event(text,text) to anon, authenticated;

-- los chats se borran a los 90 días (privacidad)
select cron.schedule('catta-chat-limpieza','30 3 * * *',$$delete from public.chat_msgs where created_at < now()-interval '90 days'$$)
where not exists (select 1 from cron.job where jobname='catta-chat-limpieza');

-- contenido inicial: solo hechos que ya están en la web
insert into content(key,value) values
 ('chat.config', '{"enabled":true,"daily_max":300,"per_hour":20,"ip_hour":60,"saludo":"Hola, soy el asistente de Catta Nails. Te ayudo a reservar tu cita o a resolver dudas sobre los cursos. ¿Qué necesitas?"}'::jsonb),
 ('kb.negocio', to_jsonb('Catta Nails 29 es el salón de uñas de Pilar Navarrete en Alcantarilla (Murcia, España). Pilar es Master Aplicador y Future Instructor, y trabaja con técnicas más allá del french clásico: Base Rubber (base flexible que nivela y refuerza la uña natural, para uñas que se doblan, se pelan o se rompen), Soft Gel (extensiones de gel suave, ligeras y finas, con forma almendra, cuadrada o bailarina) y Dual Form (moldes superiores rellenos de polygel para extensiones uniformes y resistentes). También hace diseño a mano alzada: french, flores, mariposas y relieves. Servicios: manos semipermanente, manos con refuerzo (rubber o builder), extensiones (polygel, Soft Gel o Dual Form) y pies (tradicional o semipermanente). El precio depende del diseño: Pilar lo confirma antes de empezar; el asistente no da cifras de precio. Las citas se reservan en la web con horas libres en tiempo real y se pueden cancelar en línea hasta 4 horas antes; después hay que escribir a Pilar. Cada cita suma un sello en la tarjeta de fidelidad, y cada amiga que reserva con tu enlace también suma. Pilar también da formación presencial en Alcantarilla con certificado firmado por ella: «Inicio en el mundo de las uñas» (desde cero, sin experiencia) y «Perfeccionamiento» (Gel, Builder Gel, Polygel y Acrílico, para quien ya hace uñas). Los cursos están pensados para mujeres. Fechas, duración y precio de los cursos los confirma Pilar al contactar a quien rellena el formulario de la página de Formación (un minuto: nombre, teléfono, Instagram y cinco preguntas de un toque).'::text))
on conflict (key) do nothing;

create or replace function catta_usage_add(p_day date, p_rules int, p_calls int, p_tin int, p_tout int) returns void
language sql security definer set search_path=public as $$
  insert into chat_usage(day,calls,tin,tout,rules) values (p_day,p_calls,p_tin,p_tout,p_rules)
  on conflict (day) do update set calls=chat_usage.calls+excluded.calls, tin=chat_usage.tin+excluded.tin, tout=chat_usage.tout+excluded.tout, rules=chat_usage.rules+excluded.rules $$;
revoke all on function catta_usage_add(date,int,int,int,int) from public, anon, authenticated;
