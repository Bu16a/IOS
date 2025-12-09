import os
import ydb
import ydb.iam

_driver = None

YDB_ENDPOINT = os.getenv("YDB_ENDPOINT")
YDB_DATABASE = os.getenv("YDB_DATABASE")


def get_driver():
    global _driver
    if _driver is not None:
        return _driver

    if not YDB_ENDPOINT or not YDB_DATABASE:
        raise ValueError("YDB_ENDPOINT and YDB_DATABASE env vars must be set")

    print(f"Connecting to YDB: {YDB_ENDPOINT} (DB: {YDB_DATABASE})")

    driver_config = ydb.DriverConfig(
        YDB_ENDPOINT,
        YDB_DATABASE,
        credentials=ydb.iam.MetadataUrlCredentials(),
    )

    driver = ydb.Driver(driver_config)
    try:
        driver.wait(fail_fast=True, timeout=15)
        _driver = driver
        return _driver
    except Exception as e:
        print(f"Error connecting to YDB: {e}")
        driver.stop()
        raise e


def create_tables():
    driver = get_driver()

    def create_table_callee(session):
        session.execute_scheme(
            """
            CREATE TABLE IF NOT EXISTS car_posts (
                id Utf8,
                title Utf8,
                price Utf8,
                created_at Datetime,
                app_version Utf8,
                backend_id Utf8,
                PRIMARY KEY (id)
            );
            """
        )

    with ydb.SessionPool(driver) as pool:
        pool.retry_operation_sync(create_table_callee)


def add_post(data: dict):
    driver = get_driver()

    query = """
    DECLARE $id AS Utf8;
    DECLARE $title AS Utf8;
    DECLARE $price AS Utf8;
    DECLARE $app_ver AS Utf8;
    DECLARE $backend_id AS Utf8;

    UPSERT INTO car_posts (id, title, price, created_at, app_version, backend_id)
    VALUES ($id, $title, $price, CurrentUtcDatetime(), $app_ver, $backend_id);
    """

    params = {
        '$id': str(data.get('id', '')),
        '$title': str(data.get('title', '')),
        '$price': str(data.get('price', '')),
        '$app_ver': str(data.get('app_version', 'Unknown')),
        '$backend_id': str(data.get('backend_id', 'Unknown'))
    }

    print(f">>> DEBUG: Sending params: {params}")

    def callee(session):
        prepared_query = session.prepare(query)
        session.transaction().execute(prepared_query, params, commit_tx=True)

    with ydb.SessionPool(driver) as pool:
        pool.retry_operation_sync(callee)


def to_str(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode('utf-8')
    return str(value)


def get_posts():
    driver = get_driver()

    def execute_select(session):
        return session.transaction().execute(
            "SELECT id, title, price, created_at, app_version, backend_id FROM car_posts ORDER BY created_at DESC LIMIT 20;",
            commit_tx=True
        )

    with ydb.SessionPool(driver) as pool:
        result_sets = pool.retry_operation_sync(execute_select)

    rows = result_sets[0].rows

    return [
        {
            "id": to_str(r.id),
            "title": to_str(r.title),
            "price": to_str(r.price),
            "created_at": to_str(r.created_at),
            "app_version": to_str(r.app_version),
            "backend_id": to_str(r.backend_id)
        }
        for r in rows
    ]