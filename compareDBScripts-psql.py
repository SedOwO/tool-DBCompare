import psycopg2
import hashlib
import sys
import difflib

conn_str_1 = "host=SERVER1 port=5432 dbname=DB user=USER password=PASSWORD"
conn_str_2 = "host=SERVER2 port=5432 dbname=DB user=USER password=PASSWORD"

object_type = "function"   # function | view | table
object_name = "schema.object_name"

outputToFile = True

server1_file = "server1_definition.sql"
server2_file = "server2_definition.sql"
diff_file = "comparison_diff.txt"


def hash_text(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def get_function_def(conn, obj):
    cur = conn.cursor()
    cur.execute("""
        SELECT pg_get_functiondef(p.oid)
        FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname || '.' || p.proname = %s
        LIMIT 1
    """, (obj,))
    res = cur.fetchone()
    cur.close()
    return res[0] if res else None


def get_view_def(conn, obj):
    cur = conn.cursor()
    cur.execute("SELECT pg_get_viewdef(%s, true)", (obj,))
    res = cur.fetchone()
    cur.close()
    return res[0] if res else None


def get_table_def(conn, obj):
    schema, table = obj.split(".")
    cur = conn.cursor()

    cur.execute("""
        SELECT string_agg(def, E'\n' ORDER BY def)
        FROM (
            SELECT
                column_name || ' ' ||
                data_type ||
                COALESCE('(' || character_maximum_length || ')','') ||
                CASE WHEN is_nullable='NO' THEN ' NOT NULL' ELSE '' END AS def
            FROM information_schema.columns
            WHERE table_schema=%s
            AND table_name=%s
        ) s
    """, (schema, table))
    columns = cur.fetchone()[0] or ""

    cur.execute("""
        SELECT string_agg(indexdef, E'\n')
        FROM pg_indexes
        WHERE schemaname=%s
        AND tablename=%s
    """, (schema, table))
    indexes = cur.fetchone()[0] or ""

    cur.execute("""
        SELECT string_agg(pg_get_constraintdef(oid), E'\n')
        FROM pg_constraint
        WHERE conrelid=%s::regclass
    """, (obj,))
    constraints = cur.fetchone()[0] or ""

    cur.close()

    return "\n".join([columns, indexes, constraints])


def get_definition(conn_str, obj_type, obj_name):
    conn = psycopg2.connect(conn_str)

    if obj_type == "function":
        definition = get_function_def(conn, obj_name)
    elif obj_type == "view":
        definition = get_view_def(conn, obj_name)
    elif obj_type == "table":
        definition = get_table_def(conn, obj_name)
    else:
        raise Exception("Unsupported object type")

    conn.close()
    return definition


def write_definition_files(def1, def2):
    with open(server1_file, "w", encoding="utf-8") as f:
        f.write(def1)

    with open(server2_file, "w", encoding="utf-8") as f:
        f.write(def2)


def write_diff_file(def1, def2):
    diff = difflib.unified_diff(
        def1.splitlines(),
        def2.splitlines(),
        fromfile="SERVER_1",
        tofile="SERVER_2",
        lineterm=""
    )

    with open(diff_file, "w", encoding="utf-8") as f:
        for line in diff:
            f.write(line + "\n")


def main():

    def1 = get_definition(conn_str_1, object_type, object_name)
    def2 = get_definition(conn_str_2, object_type, object_name)

    if not def1 or not def2:
        print("Object not found on one of the servers")
        sys.exit(1)

    hash1 = hash_text(def1)
    hash2 = hash_text(def2)

    print("Server1 Hash:", hash1)
    print("Server2 Hash:", hash2)

    if outputToFile:
        write_definition_files(def1, def2)
        write_diff_file(def1, def2)

    if hash1 == hash2:
        print("RESULT: Objects are IDENTICAL")
    else:
        print("RESULT: Objects are DIFFERENT")


if __name__ == "__main__":
    main()