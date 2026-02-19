import os, psycopg2
from app.core.config import settings, BASE_DIR
from alembic.config import Config
from alembic import script
from alembic.runtime import migration
from alembic import command, util
from app.db.session import engine
from psycopg2 import sql


def db_connection(dbname:bool = False):
    if dbname:
        con = psycopg2.connect(user=settings.ROOT_DB_USER, host=settings.DB_HOST, port=settings.DB_PORT,\
                               password=settings.ROOT_DB_PASSWORD, database=settings.DB_NAME)
        return con    
    con = psycopg2.connect(user=settings.ROOT_DB_USER, host=settings.DB_HOST, port=settings.DB_PORT, password=settings.ROOT_DB_PASSWORD)
    return con


def user_creation(con, db_name: str):
    cur = con.cursor()
    cur.execute(f"SELECT COUNT(*) FROM pg_catalog.pg_roles WHERE rolname = '{settings.DB_USER}'")
    user_exists, =  cur.fetchone()
    if user_exists == 0:
        query = sql.SQL("CREATE ROLE {0} LOGIN PASSWORD {1}").format(
            sql.Identifier(settings.DB_USER),
            sql.Literal(settings.DB_PASSWORD),
        )
        cur.execute(query.as_string(con))
        print("User Created.")
        print("Granting privileges on database to user.")
        cur.execute(f"GRANT ALL PRIVILEGES ON DATABASE {db_name} to {settings.DB_USER};")
        cur.execute(f"GRANT ALL ON SCHEMA public TO {settings.DB_USER};")
        cur.execute(f"GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO {settings.DB_USER};")
        cur.execute(f"ALTER DEFAULT PRIVILEGES FOR USER {settings.DB_USER} IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {settings.DB_USER};")
        con.commit()
        print(f"Granted privileges on database {db_name} to user.")
    else:
        print("User already exists.")


def db_creation(con):
    con.autocommit = True 
    cur = con.cursor()
    cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{settings.DB_NAME}'")
    db_exists = cur.fetchone()
    if not db_exists:
        cur.execute(f"CREATE DATABASE {settings.DB_NAME};")
        print("Database created.")
    else:
        print("Database already exists.")
    con.commit()
    return settings.DB_NAME, bool(db_exists)


def run_migrations():
    try:
        alembic_cfg = Config(os.path.join(BASE_DIR, "alembic.ini"))
        alembic_cfg.set_section_option("logger_alembic", "level", "ERROR")
        alembic_cfg.attributes['configure_logger'] = False
        command.revision(alembic_cfg, autogenerate=True)
        conn = engine.connect()
        script_ = script.ScriptDirectory.from_config(alembic_cfg)
        context = migration.MigrationContext.configure(conn)
        script_head = script_.get_current_head()
        context_head = context.get_current_revision()
        print("script_head", script_head)
        print("context_head", context_head)
        if context.get_current_revision() != script_.get_current_head():
            print("The database is not up-to-date. Upgrading the database.")
            command.upgrade(alembic_cfg, "head")
        else:
            print("The database is up-to-date. No need to run migrations.")
    except util.exc.CommandError:
        command.stamp(alembic_cfg, "head")
        print(f"Migration failed ! revert head to {context_head}")
    finally:
        print("Running finally block.")


if __name__ == "__main__":
    print("Running it as a script.")
