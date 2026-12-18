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

-- FoodBridge: donations
create table if not exists public.donations (
  id uuid primary key default gen_random_uuid(),
  donor_id uuid not null references public.users(id) on delete cascade,
  donor_name text not null,
  food_name text not null,
  quantity integer not null check (quantity > 0),
  unit text not null,
  expiry_date date not null,
  location text not null,
  status text not null default 'available'
    check (status in ('available', 'requested')),
  requested_by uuid references public.users(id),
  requested_by_name text,
  created_at timestamptz not null default now()
);

alter table public.donations enable row level security;

revoke all on public.donations from anon;
revoke all on public.donations from authenticated;
grant select on public.donations to authenticated;
grant insert (donor_id, donor_name, food_name, quantity, unit, expiry_date, location)
  on public.donations to authenticated;

-- Sirf provider/individual apni donation add kar sakte hain
drop policy if exists "donations_insert_donor" on public.donations;
create policy "donations_insert_donor" on public.donations
  for insert to authenticated
  with check (
    donor_id = auth.uid()
    and exists (select 1 from public.users
                where id = auth.uid() and role in ('provider', 'individual'))
  );

-- Donor apni donations dekhe
drop policy if exists "donations_select_donor" on public.donations;
create policy "donations_select_donor" on public.donations
  for select to authenticated using (donor_id = auth.uid());

-- NGO available donations aur apni requested donations dekhe
drop policy if exists "donations_select_ngo" on public.donations;
create policy "donations_select_ngo" on public.donations
  for select to authenticated
  using (
    exists (select 1 from public.users where id = auth.uid() and role = 'ngo')
    and (status = 'available' or requested_by = auth.uid())
  );
