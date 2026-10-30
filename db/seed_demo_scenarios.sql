-- ============================================================================
-- MCA-21 Shell Company Detection System
-- Controlled Synthetic Demo Scenarios Seed Script
--
-- Demonstration Profiles:
--   Scenario A (NOT FLAGGED):       SYN-DEMO-001
--   Scenario B (INSUFFICIENT DATA): SYN-DEMO-002
--   Scenario C (FLAGGED):           SYN-DEMO-003
--
-- Preservation Guarantee:
--   Existing company records (100 companies) are never modified or overwritten.
--   All inserted records are clearly tagged with synthetic identifiers.
-- ============================================================================

BEGIN;

-- 1. Ensure idempotency by safely removing prior runs of these demo keys
DELETE FROM public.company_ownership
WHERE parent_cin IN ('SYN-DEMO-001', 'SYN-DEMO-002', 'SYN-DEMO-003')
   OR child_cin IN ('SYN-DEMO-001', 'SYN-DEMO-002', 'SYN-DEMO-003');

DELETE FROM public.building_mapping
WHERE cin IN ('SYN-DEMO-001', 'SYN-DEMO-002', 'SYN-DEMO-003');

DELETE FROM public.company_directors
WHERE cin IN ('SYN-DEMO-001', 'SYN-DEMO-002', 'SYN-DEMO-003')
   OR din IN ('SYN90001', 'SYN90002', 'SYN90003', 'SYN90005');

DELETE FROM public.companies
WHERE cin IN ('SYN-DEMO-001', 'SYN-DEMO-002', 'SYN-DEMO-003');

-- 2. Insert Synthetic Companies
-- Scenario A: SYN-DEMO-001 (NOT FLAGGED)
-- Complete company profile, valid balanced capital ratio (1.0), isolated building (count=1), active status.
INSERT INTO public.companies (
    cin,
    company_name,
    roc,
    company_type,
    company_category,
    company_class,
    authorized_capital,
    paid_up_capital,
    registration_date,
    registered_office_address,
    listing_status,
    company_status,
    state,
    nic_code,
    industry,
    address_key,
    address_company_count,
    capital_ratio,
    building_key,
    building_company_count
) VALUES (
    'SYN-DEMO-001',
    'SYNTHETIC DEMO VERIFIED COMMERCIAL ENTERPRISES LIMITED',
    'ROC Delhi I',
    'Public',
    'Company limited by shares',
    'Public',
    10000000.00,
    10000000.00,
    '2020-03-15',
    'SYNTHETIC DEMO STANDALONE TOWER 1, CONNAUGHT PLACE, NEW DELHI 110001',
    'Unlisted',
    'Active',
    'Delhi',
    '6201',
    'Business Services',
    'demo-standalone-tower-1-cp-delhi-110001',
    1,
    1.00,
    'demo-standalone-tower-1-cp-delhi-110001',
    1
);

-- Scenario B: SYN-DEMO-002 (INSUFFICIENT DATA)
-- Deliberately incomplete profile: missing authorized/paid-up capital, missing capital ratio, missing address key and count.
INSERT INTO public.companies (
    cin,
    company_name,
    roc,
    company_type,
    company_category,
    company_class,
    authorized_capital,
    paid_up_capital,
    registration_date,
    registered_office_address,
    listing_status,
    company_status,
    state,
    nic_code,
    industry,
    address_key,
    address_company_count,
    capital_ratio,
    building_key,
    building_company_count
) VALUES (
    'SYN-DEMO-002',
    'SYNTHETIC DEMO PENDING REGISTRATION VENTURES LLP',
    'ROC Delhi I',
    'LLP',
    NULL,
    NULL,
    NULL,
    NULL,
    '2023-11-20',
    'SYNTHETIC DEMO INCOMPLETE SUITE, SECTOR 18, GURUGRAM, HARYANA 122002',
    NULL,
    'Active',
    'Haryana',
    NULL,
    'Business Services',
    NULL,
    NULL,
    NULL,
    NULL,
    NULL
);

-- Scenario C: SYN-DEMO-003 (FLAGGED)
-- Extreme capital ratio (50.0 > 10 threshold), address clustering (13 > 10 threshold), shared directorship and ownership.
INSERT INTO public.companies (
    cin,
    company_name,
    roc,
    company_type,
    company_category,
    company_class,
    authorized_capital,
    paid_up_capital,
    registration_date,
    registered_office_address,
    listing_status,
    company_status,
    state,
    nic_code,
    industry,
    address_key,
    address_company_count,
    capital_ratio,
    building_key,
    building_company_count
) VALUES (
    'SYN-DEMO-003',
    'SYNTHETIC DEMO APEX NETWORK HOLDINGS PRIVATE LIMITED',
    'ROC Uttar Pradesh II',
    'Private',
    'Company limited by shares',
    'Private',
    50000000.00,
    1000000.00,
    '2018-05-10',
    'SYNTHETIC DEMO CLUSTER HUB TOWER, SECTOR 62, NOIDA, UTTAR PRADESH 201309',
    'Unlisted',
    'Active',
    'Uttar Pradesh',
    '7010',
    'Real Estate and Renting',
    'demo-office-a-sector-62-noida-201309',
    13,
    50.00,
    'demo-office-a-sector-62-noida-201309',
    13
);

-- 3. Insert Directors
-- Sync sequence to avoid primary key conflict on serial column
SELECT setval('company_directors_id_seq', (SELECT COALESCE(MAX(id), 0) FROM public.company_directors));

-- Scenario A Directors: Unique DINs, only connected to SYN-DEMO-001
INSERT INTO public.company_directors (
    cin, din, director_name, designation, active, effective_date
) VALUES
    ('SYN-DEMO-001', 'SYN90001', 'Synthetic Demo Director Alpha', 'Director', true, '2020-03-15'),
    ('SYN-DEMO-001', 'SYN90002', 'Synthetic Demo Director Beta', 'Managing Director', true, '2020-03-15');

-- Scenario B Director: Unique DIN, single incomplete directorship
INSERT INTO public.company_directors (
    cin, din, director_name, designation, active, effective_date
) VALUES
    ('SYN-DEMO-002', 'SYN90003', 'Synthetic Demo Director Gamma', 'Designated Partner', true, '2023-11-20');

-- Scenario C Directors:
-- Shared multi-company director SYN00001 + dedicated synthetic director SYN90005
INSERT INTO public.company_directors (
    cin, din, director_name, designation, active, effective_date
) VALUES
    ('SYN-DEMO-003', 'SYN00001', 'Aarav Fiction', 'Director', true, '2018-05-10'),
    ('SYN-DEMO-003', 'SYN90005', 'Synthetic Demo Director Epsilon', 'Director', true, '2018-05-10');

-- 4. Insert Building Mapping
-- Scenario A: Unique building key
INSERT INTO public.building_mapping (cin, building_key, building_company_count)
VALUES ('SYN-DEMO-001', 'demo-standalone-tower-1-cp-delhi-110001', 1);

-- Scenario B: No building mapping record (incomplete registry data)

-- Scenario C: Clustered building mapping (sharing demo-office-a cluster)
INSERT INTO public.building_mapping (cin, building_key, building_company_count)
VALUES ('SYN-DEMO-003', 'demo-office-a-sector-62-noida-201309', 13);

-- 5. Insert Corporate Ownership Relationships
-- Scenario A: None (isolated)
-- Scenario B: None (isolated)
-- Scenario C: Direct subsidiary link (SYN-DEMO-003 owns 75% of synthetic cluster entity AAA-0103)
INSERT INTO public.company_ownership (
    parent_cin, child_cin, ownership_pct, relationship_type, source_type, is_synthetic
) VALUES (
    'SYN-DEMO-003', 'AAA-0103', 75.00, 'synthetic_parent_subsidiary', 'SYNTHETIC_DEMO', true
);

COMMIT;
