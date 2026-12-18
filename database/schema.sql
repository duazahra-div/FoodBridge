-- FoodBridge schema: Phase 2 (users)

create table if not exists public.users (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text not null,
  email text not null,
  role text not null default 'individual'
    check (role in ('provider', 'ngo', 'individual', 'admin')),
  organization_name text,
  location text,
  created_at timestamptz not null default now()
);

alter table public.users enable row level security;

-- Helper: is the current logged-in user an admin?
create or replace function public.is_admin()
returns boolean
language sql
security definer
set search_path = public
stable
as $$
  select exists (
    select 1 from public.users where id = auth.uid() and role = 'admin'
  );
$$;

-- Auto-create a profile row whenever someone signs up.
-- Only provider / ngo / individual can be chosen at signup; anything else becomes individual.
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  chosen_role text;
begin
  chosen_role := coalesce(new.raw_user_meta_data->>'role', 'individual');
  if chosen_role not in ('provider', 'ngo', 'individual') then
    chosen_role := 'individual';
  end if;

  insert into public.users (id, full_name, email, role, organization_name, location)
  values (
    new.id,
    coalesce(nullif(new.raw_user_meta_data->>'full_name', ''), 'New User'),
    new.email,
    chosen_role,
    nullif(new.raw_user_meta_data->>'organization_name', ''),
    nullif(new.raw_user_meta_data->>'location', '')
  );
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- Row Level Security policies
drop policy if exists "users_select_own" on public.users;
create policy "users_select_own" on public.users
  for select to authenticated using (id = auth.uid());

drop policy if exists "users_select_admin" on public.users;
create policy "users_select_admin" on public.users
  for select to authenticated using (public.is_admin());

drop policy if exists "users_update_own" on public.users;
create policy "users_update_own" on public.users
  for update to authenticated
  using (id = auth.uid()) with check (id = auth.uid());

-- Column-level protection: users may edit ONLY these columns (never role/email/id)
revoke all on public.users from anon;
revoke update on public.users from authenticated;
grant select on public.users to authenticated;
grant update (full_name, organization_name, location) on public.users to authenticated;