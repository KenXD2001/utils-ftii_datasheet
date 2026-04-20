from typing import Dict, List

import psycopg2
from psycopg2.extras import DictCursor
from psycopg2.extensions import connection as Connection

from .config import DatabaseConfig


def connect(config: DatabaseConfig) -> Connection:
    if config.database_url:
        return psycopg2.connect(config.database_url)

    return psycopg2.connect(
        host=config.host,
        port=config.port,
        dbname=config.dbname,
        user=config.user,
        password=config.password,
    )


def list_public_tables(conn: Connection) -> List[str]:
    query = """
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public'
      AND table_type = 'BASE TABLE'
    ORDER BY table_name;
    """
    with conn.cursor() as cursor:
        cursor.execute(query)
        return [row[0] for row in cursor.fetchall()]


def fetch_columns(conn: Connection, table_name: str) -> List[dict]:
    query = """
    SELECT column_name,
           data_type,
           is_nullable,
           column_default,
           character_maximum_length,
           numeric_precision,
           numeric_scale
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = %s
    ORDER BY ordinal_position;
    """
    with conn.cursor(cursor_factory=DictCursor) as cursor:
        cursor.execute(query, (table_name,))
        return [dict(row) for row in cursor.fetchall()]


def fetch_primary_keys(conn: Connection, table_name: str) -> List[str]:
    query = """
    SELECT kcu.column_name
    FROM information_schema.table_constraints tc
    JOIN information_schema.key_column_usage kcu
      ON tc.constraint_name = kcu.constraint_name
     AND tc.constraint_schema = kcu.constraint_schema
    WHERE tc.constraint_type = 'PRIMARY KEY'
      AND tc.table_schema = 'public'
      AND tc.table_name = %s
    ORDER BY kcu.ordinal_position;
    """
    with conn.cursor() as cursor:
        cursor.execute(query, (table_name,))
        return [row[0] for row in cursor.fetchall()]


def fetch_applied_verified_candidates(conn: Connection) -> List[Dict[str, object]]:
    query = """
    SELECT
        c.id AS application_id,
        c.name AS name,
        c.email AS email,
        c.phone_no AS mobile,
        c.created_at AS registered_date,
        pd.updated_at AS payment_upload_date,
        c.reference_id AS reference_id,
        pd.transaction_id AS dup_id,
        ast.current_status AS current_status,
        ast.payment_status AS payment_status
    FROM candidates c
    JOIN application_status ast
      ON ast.candidate_id = c.id
    JOIN (
      SELECT DISTINCT ON (candidate_id)
        id,
        candidate_id,
        transaction_id,
        updated_at
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ) pd
      ON pd.candidate_id = c.id
    WHERE ast.current_status = 'submitted'
      AND ast.payment_status = 'verified'
    ORDER BY c.id;
    """
    with conn.cursor(cursor_factory=DictCursor) as cursor:
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]


def fetch_applied_rejected_candidates(conn: Connection) -> List[Dict[str, object]]:
    query = """
    SELECT
        c.id AS application_id,
        c.name AS name,
        c.email AS email,
        c.phone_no AS mobile,
        c.created_at AS registered_date,
        pd.updated_at AS payment_upload_date,
        c.reference_id AS reference_id,
        pd.transaction_id AS dup_id,
        ast.current_status AS current_status,
        ast.payment_status AS payment_status,
        pad.remarks AS reject_remarks
    FROM candidates c
    JOIN application_status ast
      ON ast.candidate_id = c.id
    JOIN (
      SELECT DISTINCT ON (candidate_id)
        id,
        candidate_id,
        transaction_id,
        updated_at
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ) pd
      ON pd.candidate_id = c.id
    LEFT JOIN (
      SELECT DISTINCT ON (candidate_id)
        id,
        candidate_id,
        remarks
      FROM candidate_payment_additional_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ) pad
      ON pad.candidate_id = c.id
    WHERE ast.current_status = 'submitted'
      AND ast.payment_status = 'rejected'
    ORDER BY c.id;
    """
    with conn.cursor(cursor_factory=DictCursor) as cursor:
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]


def fetch_city_preference_candidates(conn: Connection) -> List[Dict[str, object]]:
    query = """
    SELECT
        c.reference_id AS reference_id,
        pd.transaction_id AS dup_id,
        c.name AS name,
        c.email AS email,
        c.phone_no AS mobile,
        cps.city_first AS city_preference
    FROM candidates c
    JOIN application_status ast
      ON ast.candidate_id = c.id
    JOIN candidates_city_preference_selections cps
      ON cps.candidate_id = c.id
    JOIN (
      SELECT DISTINCT ON (candidate_id)
        id,
        candidate_id,
        transaction_id,
        updated_at
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ) pd
      ON pd.candidate_id = c.id
    WHERE ast.current_status = 'submitted'
      AND ast.payment_status = 'verified'
    ORDER BY c.id;
    """
    with conn.cursor(cursor_factory=DictCursor) as cursor:
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]


def fetch_master_data_candidates(conn: Connection) -> List[Dict[str, object]]:
    query = """
    SELECT
        c.id AS application_id,
        c.name AS name,
        c.email AS email,
        c.phone_no AS mobile,
        c.reference_id AS reference_id,
        pd.transaction_id AS dup_id,
        ss.subject_one AS course_program_one,
        ss.subject_two AS course_program_two,
        cps.city_first AS first_city_preference,
        cps.city_second AS second_city_preference,
        cps.city_third AS third_city_preference
    FROM candidates c
    JOIN application_status ast
      ON ast.candidate_id = c.id
    JOIN candidates_subject_selections ss
      ON ss.candidate_id = c.id
    JOIN candidates_city_preference_selections cps
      ON cps.candidate_id = c.id
    JOIN (
      SELECT DISTINCT ON (candidate_id)
        id,
        candidate_id,
        transaction_id,
        updated_at
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ) pd
      ON pd.candidate_id = c.id
    WHERE ast.current_status = 'submitted'
      AND ast.payment_status = 'verified'
    ORDER BY c.id;
    """
    with conn.cursor(cursor_factory=DictCursor) as cursor:
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]


def fetch_final_master_data_candidates(conn: Connection) -> List[Dict[str, object]]:
    query = """
    WITH latest_payments AS (
      SELECT DISTINCT ON (candidate_id)
        id,
        candidate_id,
        transaction_id,
        payment_amount,
        payment_status,
        payment_method,
        payment_date,
        receipt_file_name,
        receipt_url,
        updated_at
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ), latest_application_status AS (
      SELECT DISTINCT ON (candidate_id)
        id,
        candidate_id,
        current_status,
        payment_status AS application_payment_status,
        current_process,
        updated_at
      FROM application_status
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ), additional_qualifications AS (
      SELECT
        candidate_id,
        COUNT(*) AS additional_qualifications_count,
        STRING_AGG(qualification_name, ', ' ORDER BY id) AS additional_qualification_names
      FROM candidates_additional_qualifications
      GROUP BY candidate_id
    )
    SELECT
      c.id AS application_id,
      c.reference_id AS reference_id,
      c.name AS name,
      c.email AS email,
      c.phone_no AS mobile,
      c.created_at AS created_at,
      c.updated_at AS updated_at,
      ast.current_status AS current_status,
      ast.application_payment_status AS application_payment_status,
      ast.current_process AS current_process,
      pd.full_name AS full_name,
      pd.father_name AS father_name,
      pd.mother_name AS mother_name,
      pd.date_of_birth AS date_of_birth,
      pd.gender AS gender,
      pd.specify_gender AS specify_gender,
      pd.nationality AS nationality,
      pd.specify_nationality AS specify_nationality,
      pd.category AS category,
      pd.color_blindness AS color_blindness,
      pd.disability AS disability,
      pd.disability_details AS disability_details,
      pd.disability_type AS disability_type,
      pd.scribe_required AS scribe_required,
      pd.has_category_certificate AS has_category_certificate,
      pd.has_pwd_certificate AS has_pwd_certificate,
      pd.pwd_certificate_type AS pwd_certificate_type,
      pd.category_declaration AS category_declaration,
      cd.primary_email AS communication_primary_email,
      cd.secondary_email AS communication_secondary_email,
      cd.primary_phone_no AS communication_primary_phone_no,
      cd.secondary_phone_no AS communication_secondary_phone_no,
      cd.present_address AS present_address,
      cd.present_landmark AS present_landmark,
      cd.present_state AS present_state,
      cd.present_city AS present_city,
      cd.present_pincode AS present_pincode,
      cd.secondary_address AS secondary_address,
      cd.secondary_landmark AS secondary_landmark,
      cd.secondary_state AS secondary_state,
      cd.secondary_city AS secondary_city,
      cd.secondary_pincode AS secondary_pincode,
      qd.qualification_type AS qualification_type,
      qd.graduation_status AS graduation_status,
      qd.graduation_specialization AS graduation_specialization,
      qd.graduation_state AS graduation_state,
      qd.graduation_university AS graduation_university,
      qd.graduation_roll_number AS graduation_roll_number,
      qd.graduation_passing_year AS graduation_passing_year,
      qd.graduation_grading_system AS graduation_grading_system,
      qd.graduation_percentage AS graduation_percentage,
      qd.graduation_grade AS graduation_grade,
      qd.graduation_cgpa AS graduation_cgpa,
      qd.graduation_current_semester AS graduation_current_semester,
      qd.graduation_current_sgpa AS graduation_current_sgpa,
      qd.tenth_state AS tenth_state,
      qd.tenth_board AS tenth_board,
      qd.tenth_year_of_passing AS tenth_year_of_passing,
      qd.tenth_total_obtained_marks AS tenth_total_obtained_marks,
      qd.tenth_roll_number AS tenth_roll_number,
      qd.tenth_grading_system AS tenth_grading_system,
      qd.tenth_percentage AS tenth_percentage,
      qd.tenth_grade AS tenth_grade,
      qd.tenth_cgpa AS tenth_cgpa,
      qd.twelfth_state AS twelfth_state,
      qd.twelfth_board AS twelfth_board,
      qd.twelfth_year_of_passing AS twelfth_year_of_passing,
      qd.twelfth_total_obtained_marks AS twelfth_total_obtained_marks,
      qd.twelfth_grading_system AS twelfth_grading_system,
      qd.twelfth_percentage AS twelfth_percentage,
      qd.twelfth_grade AS twelfth_grade,
      qd.twelfth_cgpa AS twelfth_cgpa,
      qd.diploma_state AS diploma_state,
      qd.diploma_institution AS diploma_institution,
      qd.diploma_stream AS diploma_stream,
      qd.diploma_year_of_passing AS diploma_year_of_passing,
      qd.diploma_total_obtained_marks AS diploma_total_obtained_marks,
      qd.diploma_grading_system AS diploma_grading_system,
      qd.diploma_percentage AS diploma_percentage,
      qd.diploma_grade AS diploma_grade,
      qd.diploma_cgpa AS diploma_cgpa,
      ss.subject_one AS subject_one,
      ss.subject_two AS subject_two,
      ss.combination_code AS combination_code,
      ss.group_a_course_id AS group_a_course_id,
      ss.group_b_course_id AS group_b_course_id,
      ss.preference AS preference,
      ss.selection_type AS selection_type,
      cps.city_first AS city_first,
      cps.city_second AS city_second,
      cps.city_third AS city_third,
      pay.transaction_id AS payment_transaction_id,
      pay.payment_amount AS payment_amount,
      pay.payment_status AS payment_status,
      pay.payment_method AS payment_method,
      pay.payment_date AS payment_date,
      pay.receipt_file_name AS receipt_file_name,
      pay.receipt_url AS receipt_url,
      pay.updated_at AS payment_upload_date,
      aq.additional_qualifications_count AS additional_qualifications_count,
      aq.additional_qualification_names AS additional_qualification_names
    FROM candidates c
    LEFT JOIN candidates_personal_details pd ON pd.candidate_id = c.id
    LEFT JOIN candidates_communication_details cd ON cd.candidate_id = c.id
    LEFT JOIN candidates_qualification_details qd ON qd.candidate_id = c.id
    LEFT JOIN candidates_subject_selections ss ON ss.candidate_id = c.id
    LEFT JOIN candidates_city_preference_selections cps ON cps.candidate_id = c.id
    LEFT JOIN latest_application_status ast ON ast.candidate_id = c.id
    LEFT JOIN latest_payments pay ON pay.candidate_id = c.id
    LEFT JOIN additional_qualifications aq ON aq.candidate_id = c.id
    ORDER BY c.id;
    """
    with conn.cursor(cursor_factory=DictCursor) as cursor:
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]


def fetch_city_course_summary(conn: Connection) -> List[Dict[str, object]]:
    query = """
    WITH latest_payments AS (
      SELECT DISTINCT ON (candidate_id)
        id,
        candidate_id,
        transaction_id,
        updated_at
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ), first_preference_cities AS (
      SELECT cps.city_first AS city_name, COUNT(DISTINCT c.id) AS first_pref_count
      FROM candidates c
      JOIN application_status ast ON ast.candidate_id = c.id
      JOIN candidates_city_preference_selections cps ON cps.candidate_id = c.id
      JOIN latest_payments pd ON pd.candidate_id = c.id
      WHERE ast.current_status = 'submitted'
        AND ast.payment_status = 'verified'
        AND cps.city_first IS NOT NULL
      GROUP BY cps.city_first
    ), second_preference_cities AS (
      SELECT cps.city_second AS city_name, COUNT(DISTINCT c.id) AS second_pref_count
      FROM candidates c
      JOIN application_status ast ON ast.candidate_id = c.id
      JOIN candidates_city_preference_selections cps ON cps.candidate_id = c.id
      JOIN latest_payments pd ON pd.candidate_id = c.id
      WHERE ast.current_status = 'submitted'
        AND ast.payment_status = 'verified'
        AND cps.city_second IS NOT NULL
      GROUP BY cps.city_second
    ), third_preference_cities AS (
      SELECT cps.city_third AS city_name, COUNT(DISTINCT c.id) AS third_pref_count
      FROM candidates c
      JOIN application_status ast ON ast.candidate_id = c.id
      JOIN candidates_city_preference_selections cps ON cps.candidate_id = c.id
      JOIN latest_payments pd ON pd.candidate_id = c.id
      WHERE ast.current_status = 'submitted'
        AND ast.payment_status = 'verified'
        AND cps.city_third IS NOT NULL
      GROUP BY cps.city_third
    ), course_preferences AS (
      SELECT ss.subject_one AS course_name, COUNT(DISTINCT c.id) AS applied_count
      FROM candidates c
      JOIN application_status ast ON ast.candidate_id = c.id
      JOIN candidates_subject_selections ss ON ss.candidate_id = c.id
      JOIN latest_payments pd ON pd.candidate_id = c.id
      WHERE ast.current_status = 'submitted'
        AND ast.payment_status = 'verified'
        AND ss.subject_one IS NOT NULL
      GROUP BY ss.subject_one
    ), all_cities AS (
      SELECT city_name FROM first_preference_cities
      UNION SELECT city_name FROM second_preference_cities
      UNION SELECT city_name FROM third_preference_cities
    ), city_preferences_combined AS (
      SELECT 
        ac.city_name,
        COALESCE(fp.first_pref_count, 0) AS first_pref_count,
        COALESCE(sp.second_pref_count, 0) AS second_pref_count,
        COALESCE(tp.third_pref_count, 0) AS third_pref_count
      FROM all_cities ac
      LEFT JOIN first_preference_cities fp ON ac.city_name = fp.city_name
      LEFT JOIN second_preference_cities sp ON ac.city_name = sp.city_name
      LEFT JOIN third_preference_cities tp ON ac.city_name = tp.city_name
    )
    SELECT 
      city_name AS "City Name",
      first_pref_count AS "First Preference",
      second_pref_count AS "Second Preference", 
      third_pref_count AS "Third Preference",
      NULL AS "Course Name",
      NULL AS "Applied Count"
    FROM city_preferences_combined
    UNION ALL
    SELECT 
      NULL AS "City Name",
      NULL AS "First Preference",
      NULL AS "Second Preference",
      NULL AS "Third Preference", 
      course_name AS "Course Name",
      applied_count AS "Applied Count"
    FROM course_preferences
    ORDER BY "City Name" NULLS LAST, "Course Name";
    """
    with conn.cursor(cursor_factory=DictCursor) as cursor:
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]


def verify_city_course_data(conn: Connection) -> Dict[str, object]:
    """Verification function to validate data accuracy"""
    verification_results = {}
    
    # Verify total candidates with submitted + verified status
    total_query = """
    WITH latest_payments AS (
      SELECT DISTINCT ON (candidate_id)
        id, candidate_id
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    )
    SELECT COUNT(DISTINCT c.id) as total_candidates
    FROM candidates c
    JOIN application_status ast ON ast.candidate_id = c.id
    JOIN latest_payments pd ON pd.candidate_id = c.id
    WHERE ast.current_status = 'submitted'
      AND ast.payment_status = 'verified'
    """
    
    # Verify city preferences breakdown
    city_verify_query = """
    WITH latest_payments AS (
      SELECT DISTINCT ON (candidate_id)
        id, candidate_id
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    ), city_prefs AS (
      SELECT 
        cps.city_first,
        cps.city_second, 
        cps.city_third
      FROM candidates c
      JOIN application_status ast ON ast.candidate_id = c.id
      JOIN candidates_city_preference_selections cps ON cps.candidate_id = c.id
      JOIN latest_payments pd ON pd.candidate_id = c.id
      WHERE ast.current_status = 'submitted'
        AND ast.payment_status = 'verified'
    )
    SELECT 
      COUNT(CASE WHEN city_first IS NOT NULL THEN 1 END) as first_prefs_total,
      COUNT(CASE WHEN city_second IS NOT NULL THEN 1 END) as second_prefs_total,
      COUNT(CASE WHEN city_third IS NOT NULL THEN 1 END) as third_prefs_total
    FROM city_prefs
    """
    
    # Verify course applications
    course_verify_query = """
    WITH latest_payments AS (
      SELECT DISTINCT ON (candidate_id)
        id, candidate_id
      FROM candidate_payment_details
      ORDER BY candidate_id, updated_at DESC NULLS LAST, id DESC
    )
    SELECT COUNT(DISTINCT c.id) as course_applications
    FROM candidates c
    JOIN application_status ast ON ast.candidate_id = c.id
    JOIN candidates_subject_selections ss ON ss.candidate_id = c.id
    JOIN latest_payments pd ON pd.candidate_id = c.id
    WHERE ast.current_status = 'submitted'
      AND ast.payment_status = 'verified'
      AND ss.subject_one IS NOT NULL
    """
    
    with conn.cursor(cursor_factory=DictCursor) as cursor:
        cursor.execute(total_query)
        verification_results['total_candidates'] = cursor.fetchone()['total_candidates']
        
        cursor.execute(city_verify_query)
        city_result = cursor.fetchone()
        verification_results['city_preferences'] = {
            'first_total': city_result['first_prefs_total'],
            'second_total': city_result['second_prefs_total'],
            'third_total': city_result['third_prefs_total']
        }
        
        cursor.execute(course_verify_query)
        verification_results['course_applications'] = cursor.fetchone()['course_applications']
    
    return verification_results


def _format_column_type(row: dict) -> str:
    data_type = row["data_type"]
    if data_type == "character varying":
        length = row.get("character_maximum_length")
        return f"varchar({length})" if length else "varchar"
    if data_type == "character":
        length = row.get("character_maximum_length")
        return f"char({length})" if length else "char"
    if data_type == "numeric":
        precision = row.get("numeric_precision")
        scale = row.get("numeric_scale")
        if precision and scale is not None:
            return f"numeric({precision},{scale})"
    return data_type


def build_create_table_statement(conn: Connection, table_name: str) -> str:
    columns = fetch_columns(conn, table_name)
    primary_keys = fetch_primary_keys(conn, table_name)

    column_definitions = []
    for column in columns:
        column_type = _format_column_type(column)
        default = f" DEFAULT {column['column_default']}" if column['column_default'] else ""
        not_null = " NOT NULL" if column['is_nullable'] == 'NO' else ""
        column_definitions.append(
            f"    {column['column_name']} {column_type}{default}{not_null}"
        )

    if primary_keys:
        column_definitions.append(f"    PRIMARY KEY ({', '.join(primary_keys)})")

    statement = (
        f"CREATE TABLE public.{table_name} (\n"
        + ",\n".join(column_definitions)
        + "\n);\n"
    )
    return statement
