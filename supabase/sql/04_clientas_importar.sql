-- Catta Nails · Alta e importación de clientas desde el panel (solo funciones nuevas; no toca tablas existentes)
-- Ya aplicada en el proyecto catta-nails (migración "clientas_alta_e_importar").
create or replace function public.adm_customer_add(p jsonb) returns jsonb
language plpgsql security definer set search_path=public as $$
declare v_phone text; v_name text; v_id uuid; v_new boolean;
begin perform must_admin();
  v_name := nullif(btrim(coalesce(p->>'nombre','')),'');
  v_phone := norm_phone(p->>'telefono');
  if v_name is null then return jsonb_build_object('ok',false,'error','sin_nombre'); end if;
  if v_phone is null then return jsonb_build_object('ok',false,'error','telefono'); end if;
  select id into v_id from customers where phone=v_phone;
  v_new := v_id is null;
  if v_new then
    insert into customers(full_name,phone,notes,promo_optout,consent_at)
    values (left(v_name,80),v_phone,nullif(left(coalesce(p->>'notas',''),500),''),not coalesce((p->>'promos')::boolean,false),case when coalesce((p->>'promos')::boolean,false) then now() end)
    returning id into v_id;
  end if;
  return jsonb_build_object('ok',true,'id',v_id,'nueva',v_new);
end $$;
create or replace function public.adm_customers_import(p_rows jsonb, p_promos boolean default false) returns jsonb
language plpgsql security definer set search_path=public as $$
declare r jsonb; v_phone text; v_name text; v_ok int:=0; v_dup int:=0; v_bad int:=0; v_id uuid; n int:=0;
begin perform must_admin();
  if jsonb_typeof(p_rows)<>'array' then return jsonb_build_object('ok',false,'error','formato'); end if;
  for r in select * from jsonb_array_elements(p_rows) loop
    n:=n+1; exit when n>2000;
    v_phone:=norm_phone(r->>'telefono'); v_name:=nullif(btrim(coalesce(r->>'nombre','')),'');
    if v_phone is null then v_bad:=v_bad+1; continue; end if;
    if v_name is null then v_name:='Clienta '||right(v_phone,4); end if;
    select id into v_id from customers where phone=v_phone;
    if v_id is not null then v_dup:=v_dup+1; continue; end if;
    insert into customers(full_name,phone,promo_optout,consent_at)
    values (left(v_name,80),v_phone,not coalesce(p_promos,false),case when coalesce(p_promos,false) then now() end);
    v_ok:=v_ok+1;
  end loop;
  return jsonb_build_object('ok',true,'nuevas',v_ok,'repetidas',v_dup,'invalidas',v_bad);
end $$;
revoke all on function public.adm_customer_add(jsonb), public.adm_customers_import(jsonb,boolean) from public, anon;
grant execute on function public.adm_customer_add(jsonb), public.adm_customers_import(jsonb,boolean) to authenticated;
