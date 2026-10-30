--
-- PostgreSQL database dump
--

\restrict 4FLYLLjf0c8auX0torePRJ5TUFuzz09IcbXoMivAEO94sb7Jzw70ihUttFvQx8b

-- Dumped from database version 18.4
-- Dumped by pg_dump version 18.4

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: building_mapping; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.building_mapping (
    cin character varying(21) NOT NULL,
    building_key text,
    building_company_count integer
);


ALTER TABLE public.building_mapping OWNER TO postgres;

--
-- Name: companies; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.companies (
    cin character varying(21) NOT NULL,
    company_name text,
    roc text,
    company_type text,
    company_category text,
    company_class text,
    authorized_capital numeric,
    paid_up_capital numeric,
    registration_date date,
    registered_office_address text,
    listing_status text,
    company_status text,
    state text,
    nic_code character varying(20),
    industry text,
    address_key text,
    address_company_count integer,
    capital_ratio numeric,
    building_key text,
    building_company_count integer
);


ALTER TABLE public.companies OWNER TO postgres;

--
-- Name: company_directors; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.company_directors (
    id integer NOT NULL,
    cin character varying(21) NOT NULL,
    din character varying(8),
    director_name text,
    designation text,
    active boolean,
    effective_date date
);


ALTER TABLE public.company_directors OWNER TO postgres;

--
-- Name: company_directors_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.company_directors_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.company_directors_id_seq OWNER TO postgres;

--
-- Name: company_directors_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.company_directors_id_seq OWNED BY public.company_directors.id;


--
-- Name: company_ownership; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.company_ownership (
    parent_cin text NOT NULL,
    child_cin text NOT NULL,
    ownership_pct numeric(5,2),
    relationship_type text NOT NULL,
    source_type text DEFAULT 'SYNTHETIC_DEMO'::text NOT NULL,
    is_synthetic boolean DEFAULT true NOT NULL
);


ALTER TABLE public.company_ownership OWNER TO postgres;

--
-- Name: company_directors id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.company_directors ALTER COLUMN id SET DEFAULT nextval('public.company_directors_id_seq'::regclass);


--
-- Data for Name: building_mapping; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.building_mapping (cin, building_key, building_company_count) FROM stdin;
AAA-0034	demo-office-a-sector-62-noida-201309	12
AAA-0103	demo-office-a-sector-62-noida-201309	12
AAA-0105	demo-office-a-sector-62-noida-201309	12
AAA-0148	demo-office-a-sector-62-noida-201309	12
AAA-0185	demo-office-a-sector-62-noida-201309	12
AAA-0187	demo-office-a-sector-62-noida-201309	12
AAA-0290	demo-office-a-sector-62-noida-201309	12
AAA-0303	demo-office-a-sector-62-noida-201309	12
AAA-0339	demo-office-a-sector-62-noida-201309	12
AAA-0355	demo-office-a-sector-62-noida-201309	12
AAA-0433	demo-office-a-sector-62-noida-201309	12
AAA-0527	demo-office-a-sector-62-noida-201309	12
AAA-0583	demo-office-b-sector-18-noida-201301	12
AAA-0601	demo-office-b-sector-18-noida-201301	12
AAA-0665	demo-office-b-sector-18-noida-201301	12
AAA-0753	demo-office-b-sector-18-noida-201301	12
AAA-0772	demo-office-b-sector-18-noida-201301	12
AAA-0846	demo-office-b-sector-18-noida-201301	12
AAA-0879	demo-office-b-sector-18-noida-201301	12
AAA-0896	demo-office-b-sector-18-noida-201301	12
AAA-0909	demo-office-b-sector-18-noida-201301	12
AAA-0939	demo-office-b-sector-18-noida-201301	12
AAA-0951	demo-office-b-sector-18-noida-201301	12
AAA-0958	demo-office-b-sector-18-noida-201301	12
AAA-0967	demo-office-c-mg-road-gurugram-122002	12
AAA-0990	demo-office-c-mg-road-gurugram-122002	12
AAA-1031	demo-office-c-mg-road-gurugram-122002	12
AAA-1051	demo-office-c-mg-road-gurugram-122002	12
AAA-1068	demo-office-c-mg-road-gurugram-122002	12
AAA-1070	demo-office-c-mg-road-gurugram-122002	12
AAA-1086	demo-office-c-mg-road-gurugram-122002	12
AAA-1131	demo-office-c-mg-road-gurugram-122002	12
AAA-1231	demo-office-c-mg-road-gurugram-122002	12
AAA-1242	demo-office-c-mg-road-gurugram-122002	12
AAA-1251	demo-office-c-mg-road-gurugram-122002	12
AAA-1268	demo-office-c-mg-road-gurugram-122002	12
AAA-1284	demo-office-d-civil-lines-mathura-281001	12
AAA-1322	demo-office-d-civil-lines-mathura-281001	12
AAA-1351	demo-office-d-civil-lines-mathura-281001	12
AAA-1356	demo-office-d-civil-lines-mathura-281001	12
AAA-1358	demo-office-d-civil-lines-mathura-281001	12
AAA-1619	demo-office-d-civil-lines-mathura-281001	12
AAA-1644	demo-office-d-civil-lines-mathura-281001	12
AAA-1700	demo-office-d-civil-lines-mathura-281001	12
AAA-1727	demo-office-d-civil-lines-mathura-281001	12
AAA-1741	demo-office-d-civil-lines-mathura-281001	12
AAA-1811	demo-office-d-civil-lines-mathura-281001	12
AAA-1831	demo-office-d-civil-lines-mathura-281001	12
AAA-1887	demo-office-e-agra-up-282001	12
AAA-1908	demo-office-e-agra-up-282001	12
AAA-1950	demo-office-e-agra-up-282001	12
AAA-1981	demo-office-e-agra-up-282001	12
AAA-2041	demo-office-e-agra-up-282001	12
AAA-2189	demo-office-e-agra-up-282001	12
AAA-2218	demo-office-e-agra-up-282001	12
AAA-2254	demo-office-e-agra-up-282001	12
AAA-2266	demo-office-e-agra-up-282001	12
AAA-2313	demo-office-e-agra-up-282001	12
AAA-2317	demo-office-e-agra-up-282001	12
AAA-2333	demo-office-e-agra-up-282001	12
AAA-2334	demo-office-f-jaipur-302001	12
AAA-2413	demo-office-f-jaipur-302001	12
AAA-2440	demo-office-f-jaipur-302001	12
AAA-2445	demo-office-f-jaipur-302001	12
AAA-2462	demo-office-f-jaipur-302001	12
AAA-2501	demo-office-f-jaipur-302001	12
AAA-2518	demo-office-f-jaipur-302001	12
AAA-2531	demo-office-f-jaipur-302001	12
AAA-2722	demo-office-f-jaipur-302001	12
AAA-2840	demo-office-f-jaipur-302001	12
AAA-2893	demo-office-f-jaipur-302001	12
AAA-2907	demo-office-f-jaipur-302001	12
AAA-2908	demo-office-g-lucknow-226001	12
AAA-2940	demo-office-g-lucknow-226001	12
AAA-2969	demo-office-g-lucknow-226001	12
AAA-3109	demo-office-g-lucknow-226001	12
AAA-3219	demo-office-g-lucknow-226001	12
AAA-3246	demo-office-g-lucknow-226001	12
AAA-3322	demo-office-g-lucknow-226001	12
AAA-3562	demo-office-g-lucknow-226001	12
AAA-3595	demo-office-g-lucknow-226001	12
AAA-3617	demo-office-g-lucknow-226001	12
AAA-3649	demo-office-g-lucknow-226001	12
AAA-3704	demo-office-g-lucknow-226001	12
AAA-3706	demo-isolated-office-01-mathura-up-281001	1
AAA-3746	demo-isolated-office-02-mathura-up-281001	1
AAA-3848	demo-isolated-office-03-mathura-up-281001	1
AAA-3928	demo-isolated-office-04-mathura-up-281001	1
AAA-3938	demo-isolated-office-05-mathura-up-281001	1
AAA-4033	demo-isolated-office-06-mathura-up-281001	1
AAA-4043	demo-isolated-office-07-mathura-up-281001	1
AAA-4074	demo-isolated-office-08-mathura-up-281001	1
AAA-4136	demo-isolated-office-09-mathura-up-281001	1
AAA-4196	demo-isolated-office-10-mathura-up-281001	1
AAA-4214	demo-isolated-office-11-mathura-up-281001	1
AAA-4237	demo-isolated-office-12-mathura-up-281001	1
AAA-4323	demo-isolated-office-13-mathura-up-281001	1
AAA-4384	demo-isolated-office-14-mathura-up-281001	1
AAA-4412	demo-isolated-office-15-mathura-up-281001	1
AAA-4446	demo-isolated-office-16-mathura-up-281001	1
\.


--
-- Data for Name: companies; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.companies (cin, company_name, roc, company_type, company_category, company_class, authorized_capital, paid_up_capital, registration_date, registered_office_address, listing_status, company_status, state, nic_code, industry, address_key, address_company_count, capital_ratio, building_key, building_company_count) FROM stdin;
AAA-0034	CYBERNETYX INTERAKTIV LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2009-06-10	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Active	uttar pradesh	\N	Business Services	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0103	TAJMAHAL AFFORDABLE LUXURY TOURS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2009-08-07	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Strike Off	uttar pradesh	\N	Transport, storage and Communications	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0105	SHRIDHAR ADVICON LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2009-08-10	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0148	24 ORANGES LAB LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2009-08-26	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Active	uttar pradesh	\N	Business Services	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0185	JKS PHARMACEUTICALS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2009-09-09	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Strike Off	uttar pradesh	\N	Manufacturing (Metals and Chemicals, and products thereof)	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0187	MAX CABLES ENTERTAINMENT INDIA LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2009-09-09	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0290	SSS HOUSING LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2009-10-20	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Active	uttar pradesh	\N	Real Estate and Renting	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0303	EQUOS SOLUTION AND SERVICES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2009-10-23	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Active	uttar pradesh	\N	Business Services	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0339	PAVITA PAPERS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2009-11-03	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Active	uttar pradesh	\N	Trading	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0355	SHRINIVASA SKYSCRAPPERS & DEVELOPERS INDIA LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2009-11-10	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Strike Off	uttar pradesh	\N	Real Estate and Renting	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0433	KHATTRI FLAVOURS LIMITED LIABILITY PARTNERSHIP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2009-12-01	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Converted and Dissolved	uttar pradesh	\N	Trading	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0527	INDIAITWIZARDS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2009-12-24	SYNTHETIC DEMO OFFICE A, SECTOR 62, NOIDA, UTTAR PRADESH, INDIA 201309	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-a-sector-62-noida-201309	12	\N	demo-office-a-sector-62-noida-201309	12
AAA-0583	KHANNA AUTOWHEELS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-01-08	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Active	uttar pradesh	\N	Trading	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0601	KATAYANI BUILDERS & DEVELOPERS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-01-14	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Strike Off	uttar pradesh	\N	Real Estate and Renting	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0665	CLASSIC CONCEPT INFRA CONSTRUCTION & PROFESSIONAL LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-01-29	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Active	uttar pradesh	\N	Business Services	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0753	SOUMITR SOLUTIONS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-02-16	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Active	uttar pradesh	\N	Trading	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0772	RH ENERGY AND RESOURCES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-02-18	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Strike Off	uttar pradesh	\N	Electricity, Gas and Water companies	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0846	SAHCOM TECHNOLOGIES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-02-26	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Active	uttar pradesh	\N	Business Services	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0879	PATONOMICS INDIA LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-03-05	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Active	uttar pradesh	\N	Business Services	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0896	KCA RELEVANT TRADING CORPORATION LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-03-09	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Strike Off	uttar pradesh	\N	Trading	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0909	BUSINESS PLUS INDIA MARKETING LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-03-10	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Strike Off	uttar pradesh	\N	Trading	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0939	AVEREST TRADE CORPORATION LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-03-15	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Active	uttar pradesh	\N	Community, personal and Social Services	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0951	SMART WELDING PRODUCTS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-03-16	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Strike Off	uttar pradesh	\N	Manufacturing (Metals and Chemicals, and products thereof)	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0958	LEFINCO CONGLOMERATE LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-03-16	SYNTHETIC DEMO OFFICE B, SECTOR 18, NOIDA, UTTAR PRADESH, INDIA 201301	\N	Active	uttar pradesh	\N	Business Services	demo-office-b-sector-18-noida-201301	12	\N	demo-office-b-sector-18-noida-201301	12
AAA-0967	ULTIMA GREEN ADVISORS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-03-18	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-0990	KILKARI SHISHU & BAL CHIKITSALAY LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-03-19	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Active	uttar pradesh	\N	Community, personal and Social Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1031	PRAVIDEEP EDUCATION LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-03-26	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Strike Off	uttar pradesh	\N	Community, personal and Social Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1051	A.S.M. INFRABUILD LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-03-30	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Active	uttar pradesh	\N	Real Estate and Renting	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1068	BEELYPSE TECHNOLOGIES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-04-01	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1070	NEW RUBRIC SOLUTIONS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-04-01	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Active	uttar pradesh	\N	Business Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1086	SHAPE HOLDINGS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-04-06	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Active	uttar pradesh	\N	Business Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1131	ARTHAH GAMES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-04-19	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1231	ACERN MEDIA HOUSE LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-04-28	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1242	MICROMATRIX COMPUTERS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-04-29	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Strike Off	uttar pradesh	\N	Trading	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1251	TELEFONIKA GLOBAL NETWORKS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-04-29	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Strike Off	uttar pradesh	\N	Trading	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1268	3E SAVERS INDIA LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-05-03	SYNTHETIC DEMO OFFICE C, MG ROAD, GURUGRAM, HARYANA, INDIA 122002	\N	Active	uttar pradesh	\N	Business Services	demo-office-c-mg-road-gurugram-122002	12	\N	demo-office-c-mg-road-gurugram-122002	12
AAA-1284	VIDYA COMMERCIAL SERVICES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-05-04	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1322	MANANYA LIGHTS & ENGINEERING LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-05-11	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Manufacturing (Machinery and Equipments)	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1351	CORPORATE & TAXATION PLANNER INDIA LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-05-14	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Business Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1356	KANHA INFRATECH LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-05-18	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Real Estate and Renting	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1358	ICAM SYSTEMS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-05-18	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Converted and Dissolved	uttar pradesh	\N	Business Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1619	GREEN ARROWHEAD LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-06-18	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Business Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1644	DEVAMS RETAIL LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-06-23	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Community, personal and Social Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1700	RAKHWALA PRODUCTS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-06-30	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Trading	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1727	INTALHUCOT SOLUTIONS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-07-02	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1741	SHRI GIRIRAJJI TECHNO ENGINEERING LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-07-07	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Business Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1811	STARVISION ADVERTISING AND MARKETING LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-07-16	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1831	ALLAHABAD ADVOSEC ASSOCIATES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-07-19	SYNTHETIC DEMO OFFICE D, CIVIL LINES, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-d-civil-lines-mathura-281001	12	\N	demo-office-d-civil-lines-mathura-281001	12
AAA-1887	MUTON SOFTWARE LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-07-27	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-1908	NUBE TECHNOLOGIES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-07-28	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Active	uttar pradesh	\N	Business Services	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-1950	SAI PURU CONSULTANCY SERVICES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-08-04	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Active	uttar pradesh	\N	Business Services	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-1981	RS FLORITECH LIMITED LIABILITY PARTNERSHIP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-08-06	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Active	uttar pradesh	\N	Agriculture and Allied Activities	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2041	ULTRATUFF INDUSTRIES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-08-19	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Active	uttar pradesh	\N	Manufacturing (Metals and Chemicals, and products thereof)	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2189	MK TRADERS & SULTANPUR BUILDERS AND SUPPLIERS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-09-07	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Strike Off	uttar pradesh	\N	Construction	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2218	SHREEJEE INDUCTION FURNACE LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-09-09	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Strike Off	uttar pradesh	\N	Manufacturing (Metals and Chemicals, and products thereof)	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2254	RAYS HR CONSULTANT LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-09-14	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2266	NATH REAL ESTATE LLP	ROC Delhi I	\N	\N	\N	\N	\N	2010-09-15	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Active	uttar pradesh	\N	Real Estate and Renting	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2313	AEINO DATA SERVICES LIMITED LIABILITY PARTNERSHIP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-09-22	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2317	BRANDGROVE RETAILS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-09-22	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2333	DR. S.N. MALHOTRA HOSPITALS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-09-23	SYNTHETIC DEMO OFFICE E, AGRA, UTTAR PRADESH, INDIA 282001	\N	Active	uttar pradesh	\N	Community, personal and Social Services	demo-office-e-agra-up-282001	12	\N	demo-office-e-agra-up-282001	12
AAA-2334	MEDIVERSION FORMULATIONS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-09-23	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Strike Off	uttar pradesh	\N	Trading	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2413	ACCURACAP TECHNOLOGIES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-10-01	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Active	uttar pradesh	\N	Business Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2440	SHORE 2 SHORE VENTURES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-10-06	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Active	uttar pradesh	\N	Business Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2445	WORLDWIDE WELLNESS LIMITED LIABILITY PARTNERSHIP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-10-06	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Active	uttar pradesh	\N	Business Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2462	PINNACLE RESEARCH AND INVESTMENT SERVICES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-10-08	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Active	uttar pradesh	\N	Business Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2501	MADHAV ASSOCIATES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-10-12	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Strike Off	uttar pradesh	\N	Real Estate and Renting	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2518	PROFCON CONSULTING LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-10-15	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2531	BIGGYAPAN COMMUNICATION LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-10-18	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2722	EDULUTION TECHNOLOGIES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-11-04	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2840	KHURANA AND KHURANA CONSULTINGS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-11-19	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Strike Off	uttar pradesh	\N	Community, personal and Social Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2893	PROTORQUE EQUIPMENTS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-11-24	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Active	uttar pradesh	\N	Manufacturing (Machinery and Equipments)	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2907	EDUCARRE HUB LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-11-25	SYNTHETIC DEMO OFFICE F, JAIPUR, RAJASTHAN, INDIA 302001	\N	Strike Off	uttar pradesh	\N	Community, personal and Social Services	demo-office-f-jaipur-302001	12	\N	demo-office-f-jaipur-302001	12
AAA-2908	PURPLEWINDS CONSULTING LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-11-25	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Active	uttar pradesh	\N	Business Services	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-2940	DRP RETAIL LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-11-29	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Active	uttar pradesh	\N	Trading	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-2969	ARIL CONSULTANTS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2010-12-01	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Active	uttar pradesh	\N	Business Services	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3109	SD IDEA FACTORY LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-12-16	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Active	uttar pradesh	\N	Business Services	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3219	VSS INFRACITY LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-12-27	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Active	uttar pradesh	\N	Real Estate and Renting	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3246	WEAVER BIRDS TECHNOCREATIONS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2010-12-29	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3322	SARLKHYA ECONOMY & LEGALISATION LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-01-07	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3562	SKY FORENSIC SERVICES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2011-01-27	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Strike Off	uttar pradesh	\N	Community, personal and Social Services	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3595	SVA PACKERS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-01-31	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Strike Off	uttar pradesh	\N	Manufacturing (Paper and Paper products, Publishing, printingand reproduction of recorded media)	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3617	MANTRA DEVELOPMENTS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2011-02-01	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Active	uttar pradesh	\N	Construction	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3649	BIT VEDA SERVICES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-02-02	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Active	uttar pradesh	\N	Business Services	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3704	AHOY TELECOM CREATIONS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-02-04	SYNTHETIC DEMO OFFICE G, LUCKNOW, UTTAR PRADESH, INDIA 226001	\N	Under process of striking off	uttar pradesh	\N	Transport, storage and Communications	demo-office-g-lucknow-226001	12	\N	demo-office-g-lucknow-226001	12
AAA-3706	SST FABRICS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2011-02-07	SYNTHETIC ISOLATED DEMO OFFICE 01, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Trading	demo-isolated-office-01-mathura-up-281001	1	\N	demo-isolated-office-01-mathura-up-281001	1
AAA-3746	MASTER STROKES SERVICES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-02-09	SYNTHETIC ISOLATED DEMO OFFICE 02, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Community, personal and Social Services	demo-isolated-office-02-mathura-up-281001	1	\N	demo-isolated-office-02-mathura-up-281001	1
AAA-3848	SRI SIDDHI VINAYAK FURNITURES LIMITED LIABILITY PARTNERSHIP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2011-02-18	SYNTHETIC ISOLATED DEMO OFFICE 03, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Manufacturing (Others)	demo-isolated-office-03-mathura-up-281001	1	\N	demo-isolated-office-03-mathura-up-281001	1
AAA-3928	MAHARSHI BHRIGU PRAGATI SERVICES LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2011-02-24	SYNTHETIC ISOLATED DEMO OFFICE 04, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-isolated-office-04-mathura-up-281001	1	\N	demo-isolated-office-04-mathura-up-281001	1
AAA-3938	NEOREX HEALTHCARE LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-02-25	SYNTHETIC ISOLATED DEMO OFFICE 05, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Trading	demo-isolated-office-05-mathura-up-281001	1	\N	demo-isolated-office-05-mathura-up-281001	1
AAA-4033	ZULUSTATE LEGAL CONSULTANTS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2011-03-10	SYNTHETIC ISOLATED DEMO OFFICE 06, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-isolated-office-06-mathura-up-281001	1	\N	demo-isolated-office-06-mathura-up-281001	1
AAA-4043	GREENLOADER TECHNOLOGIES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-03-10	SYNTHETIC ISOLATED DEMO OFFICE 07, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-isolated-office-07-mathura-up-281001	1	\N	demo-isolated-office-07-mathura-up-281001	1
AAA-4074	IVS - EDUCATIONAL SERVICES LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-03-11	SYNTHETIC ISOLATED DEMO OFFICE 08, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Community, personal and Social Services	demo-isolated-office-08-mathura-up-281001	1	\N	demo-isolated-office-08-mathura-up-281001	1
AAA-4136	ASHTBIT IPR HOLDINGS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2011-03-18	SYNTHETIC ISOLATED DEMO OFFICE 09, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Business Services	demo-isolated-office-09-mathura-up-281001	1	\N	demo-isolated-office-09-mathura-up-281001	1
AAA-4196	GEO EDGE MODELING & MAPPING CONSULTANTS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-03-23	SYNTHETIC ISOLATED DEMO OFFICE 10, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-isolated-office-10-mathura-up-281001	1	\N	demo-isolated-office-10-mathura-up-281001	1
AAA-4214	R.C.P.L. ORNAMENTS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-03-23	SYNTHETIC ISOLATED DEMO OFFICE 11, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Manufacturing (Metals and Chemicals, and products thereof)	demo-isolated-office-11-mathura-up-281001	1	\N	demo-isolated-office-11-mathura-up-281001	1
AAA-4237	BBV CONSULTANTS LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-03-25	SYNTHETIC ISOLATED DEMO OFFICE 12, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Business Services	demo-isolated-office-12-mathura-up-281001	1	\N	demo-isolated-office-12-mathura-up-281001	1
AAA-4323	RRA SOFTWARE MANAGEMENT LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-04-01	SYNTHETIC ISOLATED DEMO OFFICE 13, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Business Services	demo-isolated-office-13-mathura-up-281001	1	\N	demo-isolated-office-13-mathura-up-281001	1
AAA-4384	MICRO NEED BUSINESS SOLUTION LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-04-05	SYNTHETIC ISOLATED DEMO OFFICE 14, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-isolated-office-14-mathura-up-281001	1	\N	demo-isolated-office-14-mathura-up-281001	1
AAA-4412	GURDEVI SALES CORPORATION LLP	ROC Uttar Pradesh II	\N	\N	\N	\N	\N	2011-04-08	SYNTHETIC ISOLATED DEMO OFFICE 15, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Strike Off	uttar pradesh	\N	Business Services	demo-isolated-office-15-mathura-up-281001	1	\N	demo-isolated-office-15-mathura-up-281001	1
AAA-4446	RAJNIWAS REALTORS LLP	ROC Uttar Pradesh I	\N	\N	\N	\N	\N	2011-04-11	SYNTHETIC ISOLATED DEMO OFFICE 16, MATHURA, UTTAR PRADESH, INDIA 281001	\N	Active	uttar pradesh	\N	Real Estate and Renting	demo-isolated-office-16-mathura-up-281001	1	\N	demo-isolated-office-16-mathura-up-281001	1
\.


--
-- Data for Name: company_directors; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.company_directors (id, cin, din, director_name, designation, active, effective_date) FROM stdin;
1	AAA-0034	SYN00001	Aarav Fiction	Director	t	2017-04-01
2	AAA-0034	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
3	AAA-0103	SYN00001	Aarav Fiction	Director	t	2017-04-01
4	AAA-0103	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
5	AAA-0103	SYN00015	Yash Rao	Director	t	2023-04-01
6	AAA-0105	SYN00001	Aarav Fiction	Director	t	2017-04-01
7	AAA-0105	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
8	AAA-0105	SYN00015	Yash Rao	Director	t	2023-04-01
9	AAA-0105	SYN00022	Zoya Fiction	Director	t	2017-04-01
10	AAA-0148	SYN00001	Aarav Fiction	Director	t	2017-04-01
11	AAA-0148	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
12	AAA-0185	SYN00001	Aarav Fiction	Director	t	2017-04-01
13	AAA-0185	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
14	AAA-0185	SYN00015	Yash Rao	Director	t	2023-04-01
15	AAA-0187	SYN00001	Aarav Fiction	Director	t	2017-04-01
16	AAA-0187	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
17	AAA-0187	SYN00015	Yash Rao	Director	t	2023-04-01
18	AAA-0187	SYN00021	Ira Sample	Director	t	2021-04-01
19	AAA-0290	SYN00001	Aarav Fiction	Director	t	2017-04-01
20	AAA-0290	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
21	AAA-0303	SYN00001	Aarav Fiction	Director	t	2017-04-01
22	AAA-0303	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
23	AAA-0303	SYN00015	Yash Rao	Director	t	2023-04-01
24	AAA-0339	SYN00001	Aarav Fiction	Director	t	2017-04-01
25	AAA-0339	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
26	AAA-0339	SYN00015	Yash Rao	Director	t	2023-04-01
27	AAA-0355	SYN00001	Aarav Fiction	Director	t	2017-04-01
28	AAA-0355	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
29	AAA-0433	SYN00001	Aarav Fiction	Director	t	2017-04-01
30	AAA-0433	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
31	AAA-0433	SYN00015	Yash Rao	Director	t	2023-04-01
32	AAA-0527	SYN00001	Aarav Fiction	Director	t	2017-04-01
33	AAA-0527	SYN00002	Vihaan Kapoor	Director	t	2018-04-01
34	AAA-0527	SYN00015	Yash Rao	Director	t	2023-04-01
35	AAA-0583	SYN00003	Mira Sandbox	Director	t	2019-04-01
36	AAA-0583	SYN00004	Aditya Test	Director	t	2020-04-01
37	AAA-0601	SYN00003	Mira Sandbox	Director	t	2019-04-01
38	AAA-0601	SYN00004	Aditya Test	Director	t	2020-04-01
39	AAA-0601	SYN00016	Neel Model	Director	t	2024-04-01
40	AAA-0665	SYN00003	Mira Sandbox	Director	t	2019-04-01
41	AAA-0665	SYN00004	Aditya Test	Director	t	2020-04-01
42	AAA-0665	SYN00016	Neel Model	Director	t	2024-04-01
43	AAA-0665	SYN00023	Aman Example	Director	t	2018-04-01
44	AAA-0753	SYN00003	Mira Sandbox	Director	t	2019-04-01
45	AAA-0753	SYN00004	Aditya Test	Director	t	2020-04-01
46	AAA-0772	SYN00003	Mira Sandbox	Director	t	2019-04-01
47	AAA-0772	SYN00004	Aditya Test	Director	t	2020-04-01
48	AAA-0772	SYN00016	Neel Model	Director	t	2024-04-01
49	AAA-0846	SYN00003	Mira Sandbox	Director	t	2019-04-01
50	AAA-0846	SYN00004	Aditya Test	Director	t	2020-04-01
51	AAA-0846	SYN00016	Neel Model	Director	t	2024-04-01
52	AAA-0846	SYN00021	Ira Sample	Director	t	2021-04-01
53	AAA-0879	SYN00003	Mira Sandbox	Director	t	2019-04-01
54	AAA-0879	SYN00004	Aditya Test	Director	t	2020-04-01
55	AAA-0896	SYN00003	Mira Sandbox	Director	t	2019-04-01
56	AAA-0896	SYN00004	Aditya Test	Director	t	2020-04-01
57	AAA-0896	SYN00016	Neel Model	Director	t	2024-04-01
58	AAA-0909	SYN00003	Mira Sandbox	Director	t	2019-04-01
59	AAA-0909	SYN00004	Aditya Test	Director	t	2020-04-01
60	AAA-0909	SYN00016	Neel Model	Director	t	2024-04-01
61	AAA-0939	SYN00003	Mira Sandbox	Director	t	2019-04-01
62	AAA-0939	SYN00004	Aditya Test	Director	t	2020-04-01
63	AAA-0951	SYN00003	Mira Sandbox	Director	t	2019-04-01
64	AAA-0951	SYN00004	Aditya Test	Director	t	2020-04-01
65	AAA-0951	SYN00016	Neel Model	Director	t	2024-04-01
66	AAA-0958	SYN00003	Mira Sandbox	Director	t	2019-04-01
67	AAA-0958	SYN00004	Aditya Test	Director	t	2020-04-01
68	AAA-0958	SYN00016	Neel Model	Director	t	2024-04-01
69	AAA-0967	SYN00005	Ishaan Prototype	Director	t	2021-04-01
70	AAA-0967	SYN00006	Krish Demo	Director	t	2022-04-01
71	AAA-0990	SYN00005	Ishaan Prototype	Director	t	2021-04-01
72	AAA-0990	SYN00006	Krish Demo	Director	t	2022-04-01
73	AAA-0990	SYN00017	Parth Sharma	Director	t	2017-04-01
74	AAA-1031	SYN00005	Ishaan Prototype	Director	t	2021-04-01
75	AAA-1031	SYN00006	Krish Demo	Director	t	2022-04-01
76	AAA-1031	SYN00017	Parth Sharma	Director	t	2017-04-01
77	AAA-1031	SYN00024	Meera Test	Director	t	2019-04-01
78	AAA-1051	SYN00005	Ishaan Prototype	Director	t	2021-04-01
79	AAA-1051	SYN00006	Krish Demo	Director	t	2022-04-01
80	AAA-1068	SYN00005	Ishaan Prototype	Director	t	2021-04-01
81	AAA-1068	SYN00006	Krish Demo	Director	t	2022-04-01
82	AAA-1068	SYN00017	Parth Sharma	Director	t	2017-04-01
83	AAA-1070	SYN00005	Ishaan Prototype	Director	t	2021-04-01
84	AAA-1070	SYN00006	Krish Demo	Director	t	2022-04-01
85	AAA-1070	SYN00017	Parth Sharma	Director	t	2017-04-01
86	AAA-1070	SYN00021	Ira Sample	Director	t	2021-04-01
87	AAA-1086	SYN00005	Ishaan Prototype	Director	t	2021-04-01
88	AAA-1086	SYN00006	Krish Demo	Director	t	2022-04-01
89	AAA-1131	SYN00005	Ishaan Prototype	Director	t	2021-04-01
90	AAA-1131	SYN00006	Krish Demo	Director	t	2022-04-01
91	AAA-1131	SYN00017	Parth Sharma	Director	t	2017-04-01
92	AAA-1231	SYN00005	Ishaan Prototype	Director	t	2021-04-01
93	AAA-1231	SYN00006	Krish Demo	Director	t	2022-04-01
94	AAA-1231	SYN00017	Parth Sharma	Director	t	2017-04-01
95	AAA-1242	SYN00005	Ishaan Prototype	Director	t	2021-04-01
96	AAA-1242	SYN00006	Krish Demo	Director	t	2022-04-01
97	AAA-1251	SYN00005	Ishaan Prototype	Director	t	2021-04-01
98	AAA-1251	SYN00006	Krish Demo	Director	t	2022-04-01
99	AAA-1251	SYN00017	Parth Sharma	Director	t	2017-04-01
100	AAA-1268	SYN00005	Ishaan Prototype	Director	t	2021-04-01
101	AAA-1268	SYN00006	Krish Demo	Director	t	2022-04-01
102	AAA-1268	SYN00017	Parth Sharma	Director	t	2017-04-01
103	AAA-1284	SYN00007	Reyansh Sample	Director	t	2023-04-01
104	AAA-1284	SYN00008	Kabir Mock	Director	t	2024-04-01
105	AAA-1322	SYN00007	Reyansh Sample	Director	t	2023-04-01
106	AAA-1322	SYN00008	Kabir Mock	Director	t	2024-04-01
107	AAA-1322	SYN00018	Samar Synthetic	Director	t	2018-04-01
108	AAA-1351	SYN00007	Reyansh Sample	Director	t	2023-04-01
109	AAA-1351	SYN00008	Kabir Mock	Director	t	2024-04-01
110	AAA-1351	SYN00018	Samar Synthetic	Director	t	2018-04-01
111	AAA-1351	SYN00025	Dhruv Demo	Director	t	2020-04-01
112	AAA-1356	SYN00007	Reyansh Sample	Director	t	2023-04-01
113	AAA-1356	SYN00008	Kabir Mock	Director	t	2024-04-01
114	AAA-1358	SYN00007	Reyansh Sample	Director	t	2023-04-01
115	AAA-1358	SYN00008	Kabir Mock	Director	t	2024-04-01
116	AAA-1358	SYN00018	Samar Synthetic	Director	t	2018-04-01
117	AAA-1619	SYN00007	Reyansh Sample	Director	t	2023-04-01
118	AAA-1619	SYN00008	Kabir Mock	Director	t	2024-04-01
119	AAA-1619	SYN00018	Samar Synthetic	Director	t	2018-04-01
120	AAA-1619	SYN00021	Ira Sample	Director	t	2021-04-01
121	AAA-1644	SYN00007	Reyansh Sample	Director	t	2023-04-01
122	AAA-1644	SYN00008	Kabir Mock	Director	t	2024-04-01
123	AAA-1700	SYN00007	Reyansh Sample	Director	t	2023-04-01
124	AAA-1700	SYN00008	Kabir Mock	Director	t	2024-04-01
125	AAA-1700	SYN00018	Samar Synthetic	Director	t	2018-04-01
126	AAA-1727	SYN00007	Reyansh Sample	Director	t	2023-04-01
127	AAA-1727	SYN00008	Kabir Mock	Director	t	2024-04-01
128	AAA-1727	SYN00018	Samar Synthetic	Director	t	2018-04-01
129	AAA-1741	SYN00007	Reyansh Sample	Director	t	2023-04-01
130	AAA-1741	SYN00008	Kabir Mock	Director	t	2024-04-01
131	AAA-1811	SYN00007	Reyansh Sample	Director	t	2023-04-01
132	AAA-1811	SYN00008	Kabir Mock	Director	t	2024-04-01
133	AAA-1811	SYN00018	Samar Synthetic	Director	t	2018-04-01
134	AAA-1831	SYN00007	Reyansh Sample	Director	t	2023-04-01
135	AAA-1831	SYN00008	Kabir Mock	Director	t	2024-04-01
136	AAA-1831	SYN00018	Samar Synthetic	Director	t	2018-04-01
137	AAA-1887	SYN00009	Ritvik Example	Director	t	2017-04-01
138	AAA-1887	SYN00010	Dev Verma	Director	t	2018-04-01
139	AAA-1908	SYN00009	Ritvik Example	Director	t	2017-04-01
140	AAA-1908	SYN00010	Dev Verma	Director	t	2018-04-01
141	AAA-1908	SYN00019	Veda Mehta	Director	t	2019-04-01
142	AAA-1950	SYN00009	Ritvik Example	Director	t	2017-04-01
143	AAA-1950	SYN00010	Dev Verma	Director	t	2018-04-01
144	AAA-1950	SYN00019	Veda Mehta	Director	t	2019-04-01
145	AAA-1950	SYN00026	Anaya Sample	Director	t	2021-04-01
146	AAA-1981	SYN00009	Ritvik Example	Director	t	2017-04-01
147	AAA-1981	SYN00010	Dev Verma	Director	t	2018-04-01
148	AAA-2041	SYN00009	Ritvik Example	Director	t	2017-04-01
149	AAA-2041	SYN00010	Dev Verma	Director	t	2018-04-01
150	AAA-2041	SYN00019	Veda Mehta	Director	t	2019-04-01
151	AAA-2189	SYN00009	Ritvik Example	Director	t	2017-04-01
152	AAA-2189	SYN00010	Dev Verma	Director	t	2018-04-01
153	AAA-2189	SYN00019	Veda Mehta	Director	t	2019-04-01
154	AAA-2189	SYN00021	Ira Sample	Director	t	2021-04-01
155	AAA-2218	SYN00009	Ritvik Example	Director	t	2017-04-01
156	AAA-2218	SYN00010	Dev Verma	Director	t	2018-04-01
157	AAA-2254	SYN00009	Ritvik Example	Director	t	2017-04-01
158	AAA-2254	SYN00010	Dev Verma	Director	t	2018-04-01
159	AAA-2254	SYN00019	Veda Mehta	Director	t	2019-04-01
160	AAA-2266	SYN00009	Ritvik Example	Director	t	2017-04-01
161	AAA-2266	SYN00010	Dev Verma	Director	t	2018-04-01
162	AAA-2266	SYN00019	Veda Mehta	Director	t	2019-04-01
163	AAA-2313	SYN00009	Ritvik Example	Director	t	2017-04-01
164	AAA-2313	SYN00010	Dev Verma	Director	t	2018-04-01
165	AAA-2317	SYN00009	Ritvik Example	Director	t	2017-04-01
166	AAA-2317	SYN00010	Dev Verma	Director	t	2018-04-01
167	AAA-2317	SYN00019	Veda Mehta	Director	t	2019-04-01
168	AAA-2333	SYN00009	Ritvik Example	Director	t	2017-04-01
169	AAA-2333	SYN00010	Dev Verma	Director	t	2018-04-01
170	AAA-2333	SYN00019	Veda Mehta	Director	t	2019-04-01
171	AAA-2334	SYN00011	Kunal Sandbox	Director	t	2019-04-01
172	AAA-2334	SYN00012	Arjun Demo	Director	t	2020-04-01
173	AAA-2413	SYN00011	Kunal Sandbox	Director	t	2019-04-01
174	AAA-2413	SYN00012	Arjun Demo	Director	t	2020-04-01
175	AAA-2413	SYN00020	Nisha Demo	Director	t	2020-04-01
176	AAA-2440	SYN00011	Kunal Sandbox	Director	t	2019-04-01
177	AAA-2440	SYN00012	Arjun Demo	Director	t	2020-04-01
178	AAA-2440	SYN00020	Nisha Demo	Director	t	2020-04-01
179	AAA-2440	SYN00027	Kabir Synthetic	Director	t	2022-04-01
180	AAA-2445	SYN00011	Kunal Sandbox	Director	t	2019-04-01
181	AAA-2445	SYN00012	Arjun Demo	Director	t	2020-04-01
182	AAA-2462	SYN00011	Kunal Sandbox	Director	t	2019-04-01
183	AAA-2462	SYN00012	Arjun Demo	Director	t	2020-04-01
184	AAA-2462	SYN00020	Nisha Demo	Director	t	2020-04-01
185	AAA-2501	SYN00011	Kunal Sandbox	Director	t	2019-04-01
186	AAA-2501	SYN00012	Arjun Demo	Director	t	2020-04-01
187	AAA-2501	SYN00020	Nisha Demo	Director	t	2020-04-01
188	AAA-2501	SYN00021	Ira Sample	Director	t	2021-04-01
189	AAA-2518	SYN00011	Kunal Sandbox	Director	t	2019-04-01
190	AAA-2518	SYN00012	Arjun Demo	Director	t	2020-04-01
191	AAA-2531	SYN00011	Kunal Sandbox	Director	t	2019-04-01
192	AAA-2531	SYN00012	Arjun Demo	Director	t	2020-04-01
193	AAA-2531	SYN00020	Nisha Demo	Director	t	2020-04-01
194	AAA-2722	SYN00011	Kunal Sandbox	Director	t	2019-04-01
195	AAA-2722	SYN00012	Arjun Demo	Director	t	2020-04-01
196	AAA-2722	SYN00020	Nisha Demo	Director	t	2020-04-01
197	AAA-2840	SYN00011	Kunal Sandbox	Director	t	2019-04-01
198	AAA-2840	SYN00012	Arjun Demo	Director	t	2020-04-01
199	AAA-2893	SYN00011	Kunal Sandbox	Director	t	2019-04-01
200	AAA-2893	SYN00012	Arjun Demo	Director	t	2020-04-01
201	AAA-2893	SYN00020	Nisha Demo	Director	t	2020-04-01
202	AAA-2907	SYN00011	Kunal Sandbox	Director	t	2019-04-01
203	AAA-2907	SYN00012	Arjun Demo	Director	t	2020-04-01
204	AAA-2907	SYN00020	Nisha Demo	Director	t	2020-04-01
205	AAA-2908	SYN00013	Rohan Example	Director	t	2021-04-01
206	AAA-2908	SYN00014	Aarohi Verma	Director	t	2022-04-01
207	AAA-2940	SYN00013	Rohan Example	Director	t	2021-04-01
208	AAA-2940	SYN00014	Aarohi Verma	Director	t	2022-04-01
209	AAA-2940	SYN00021	Ira Sample	Director	t	2021-04-01
210	AAA-2969	SYN00013	Rohan Example	Director	t	2021-04-01
211	AAA-2969	SYN00014	Aarohi Verma	Director	t	2022-04-01
212	AAA-2969	SYN00021	Ira Sample	Director	t	2021-04-01
213	AAA-2969	SYN00022	Zoya Fiction	Director	t	2017-04-01
214	AAA-3109	SYN00013	Rohan Example	Director	t	2021-04-01
215	AAA-3109	SYN00014	Aarohi Verma	Director	t	2022-04-01
216	AAA-3219	SYN00013	Rohan Example	Director	t	2021-04-01
217	AAA-3219	SYN00014	Aarohi Verma	Director	t	2022-04-01
218	AAA-3219	SYN00021	Ira Sample	Director	t	2021-04-01
219	AAA-3246	SYN00013	Rohan Example	Director	t	2021-04-01
220	AAA-3246	SYN00014	Aarohi Verma	Director	t	2022-04-01
221	AAA-3246	SYN00021	Ira Sample	Director	t	2021-04-01
222	AAA-3322	SYN00013	Rohan Example	Director	t	2021-04-01
223	AAA-3322	SYN00014	Aarohi Verma	Director	t	2022-04-01
224	AAA-3562	SYN00013	Rohan Example	Director	t	2021-04-01
225	AAA-3562	SYN00014	Aarohi Verma	Director	t	2022-04-01
226	AAA-3562	SYN00021	Ira Sample	Director	t	2021-04-01
227	AAA-3595	SYN00013	Rohan Example	Director	t	2021-04-01
228	AAA-3595	SYN00014	Aarohi Verma	Director	t	2022-04-01
229	AAA-3595	SYN00021	Ira Sample	Director	t	2021-04-01
230	AAA-3595	SYN00022	Zoya Fiction	Director	t	2017-04-01
231	AAA-3617	SYN00013	Rohan Example	Director	t	2021-04-01
232	AAA-3617	SYN00014	Aarohi Verma	Director	t	2022-04-01
233	AAA-3649	SYN00013	Rohan Example	Director	t	2021-04-01
234	AAA-3649	SYN00014	Aarohi Verma	Director	t	2022-04-01
235	AAA-3649	SYN00021	Ira Sample	Director	t	2021-04-01
236	AAA-3704	SYN00013	Rohan Example	Director	t	2021-04-01
237	AAA-3704	SYN00014	Aarohi Verma	Director	t	2022-04-01
238	AAA-3704	SYN00021	Ira Sample	Director	t	2021-04-01
239	AAA-3706	SYN00009	Ritvik Example	Director	t	2017-04-01
240	AAA-3706	SYN00024	Meera Test	Director	t	2019-04-01
241	AAA-3746	SYN00028	Demo Director 33	Director	t	2017-04-01
242	AAA-3746	SYN00029	Demo Director 34	Director	t	2018-04-01
243	AAA-3848	SYN00030	Demo Director 35	Director	t	2019-04-01
244	AAA-3848	SYN00031	Demo Director 36	Director	t	2020-04-01
245	AAA-3928	SYN00012	Arjun Demo	Director	t	2020-04-01
246	AAA-3928	SYN00027	Kabir Synthetic	Director	t	2022-04-01
247	AAA-3938	SYN00032	Demo Director 39	Director	t	2023-04-01
248	AAA-3938	SYN00033	Demo Director 40	Director	t	2024-04-01
249	AAA-4033	SYN00034	Demo Director 41	Director	t	2017-04-01
250	AAA-4033	SYN00035	Demo Director 42	Director	t	2018-04-01
251	AAA-4043	SYN00009	Ritvik Example	Director	t	2017-04-01
252	AAA-4043	SYN00026	Anaya Sample	Director	t	2021-04-01
253	AAA-4074	SYN00036	Demo Director 45	Director	t	2021-04-01
254	AAA-4074	SYN00037	Demo Director 46	Director	t	2022-04-01
255	AAA-4136	SYN00038	Demo Director 47	Director	t	2023-04-01
256	AAA-4136	SYN00039	Demo Director 48	Director	t	2024-04-01
257	AAA-4196	SYN00012	Arjun Demo	Director	t	2020-04-01
258	AAA-4196	SYN00025	Dhruv Demo	Director	t	2020-04-01
259	AAA-4214	SYN00040	Demo Director 51	Director	t	2019-04-01
260	AAA-4214	SYN00041	Demo Director 52	Director	t	2020-04-01
261	AAA-4237	SYN00042	Demo Director 53	Director	t	2021-04-01
262	AAA-4237	SYN00043	Demo Director 54	Director	t	2022-04-01
263	AAA-4323	SYN00009	Ritvik Example	Director	t	2017-04-01
264	AAA-4323	SYN00024	Meera Test	Director	t	2019-04-01
265	AAA-4384	SYN00044	Demo Director 57	Director	t	2017-04-01
266	AAA-4384	SYN00045	Demo Director 58	Director	t	2018-04-01
267	AAA-4412	SYN00046	Demo Director 59	Director	t	2019-04-01
268	AAA-4412	SYN00047	Demo Director 60	Director	t	2020-04-01
269	AAA-4446	SYN00012	Arjun Demo	Director	t	2020-04-01
270	AAA-4446	SYN00027	Kabir Synthetic	Director	t	2022-04-01
\.


--
-- Data for Name: company_ownership; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.company_ownership (parent_cin, child_cin, ownership_pct, relationship_type, source_type, is_synthetic) FROM stdin;
AAA-0034	AAA-0105	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0034	AAA-0148	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0034	AAA-0185	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0034	AAA-0290	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0034	AAA-0303	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0034	AAA-0339	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0034	AAA-0433	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0034	AAA-0527	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0583	AAA-0665	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0583	AAA-0753	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0583	AAA-0772	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0583	AAA-0879	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0583	AAA-0896	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0583	AAA-0909	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0583	AAA-0951	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0583	AAA-0958	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0967	AAA-1031	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0967	AAA-1051	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0967	AAA-1068	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0967	AAA-1086	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0967	AAA-1131	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0967	AAA-1231	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0967	AAA-1251	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0967	AAA-1268	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1284	AAA-1351	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1284	AAA-1356	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1284	AAA-1358	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1284	AAA-1644	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1284	AAA-1700	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1284	AAA-1727	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1284	AAA-1811	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1284	AAA-1831	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1887	AAA-1950	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1887	AAA-1981	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1887	AAA-2041	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1887	AAA-2218	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1887	AAA-2254	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1887	AAA-2266	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1887	AAA-2317	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-1887	AAA-2333	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2334	AAA-2440	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2334	AAA-2445	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2334	AAA-2462	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2334	AAA-2518	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2334	AAA-2531	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2334	AAA-2722	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2334	AAA-2893	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2334	AAA-2907	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2908	AAA-2969	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2908	AAA-3109	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2908	AAA-3219	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2908	AAA-3322	25.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2908	AAA-3562	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2908	AAA-3595	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2908	AAA-3649	51.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-2908	AAA-3704	75.00	synthetic_parent_subsidiary	SYNTHETIC_DEMO	t
AAA-0034	AAA-0601	51.00	synthetic_cross_cluster_link	SYNTHETIC_DEMO	t
AAA-0583	AAA-0990	51.00	synthetic_cross_cluster_link	SYNTHETIC_DEMO	t
AAA-0967	AAA-1322	51.00	synthetic_cross_cluster_link	SYNTHETIC_DEMO	t
AAA-1284	AAA-1908	51.00	synthetic_cross_cluster_link	SYNTHETIC_DEMO	t
AAA-1887	AAA-2413	51.00	synthetic_cross_cluster_link	SYNTHETIC_DEMO	t
AAA-2334	AAA-2940	51.00	synthetic_cross_cluster_link	SYNTHETIC_DEMO	t
AAA-0290	AAA-3595	51.00	synthetic_cross_cluster_link	SYNTHETIC_DEMO	t
AAA-0879	AAA-2893	51.00	synthetic_cross_cluster_link	SYNTHETIC_DEMO	t
\.


--
-- Name: company_directors_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.company_directors_id_seq', 1, false);


--
-- Name: building_mapping building_mapping_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.building_mapping
    ADD CONSTRAINT building_mapping_pkey PRIMARY KEY (cin);


--
-- Name: companies companies_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.companies
    ADD CONSTRAINT companies_pkey PRIMARY KEY (cin);


--
-- Name: company_directors company_directors_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.company_directors
    ADD CONSTRAINT company_directors_pkey PRIMARY KEY (id);


--
-- Name: company_ownership company_ownership_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.company_ownership
    ADD CONSTRAINT company_ownership_pkey PRIMARY KEY (parent_cin, child_cin);


--
-- PostgreSQL database dump complete
--

\unrestrict 4FLYLLjf0c8auX0torePRJ5TUFuzz09IcbXoMivAEO94sb7Jzw70ihUttFvQx8b

