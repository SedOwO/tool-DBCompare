# PostgreSQL Object Comparison Tool

This tool compares the **definition of a PostgreSQL database object** across two different servers. It retrieves the object definition directly from PostgreSQL system catalogs, hashes the definitions, and reports whether the objects are identical.

The comparison ignores **permissions, ownership, and grants**. Only the **actual structural definition** of the object is compared.

---

## Supported Object Types

* Functions
* Views
* Tables

---

## Files

```
compareDBScripts.py
server1_definition.sql
server2_definition.sql
comparison_diff.txt
```

| File                     | Description                                                               |
| ------------------------ | ------------------------------------------------------------------------- |
| `compareDBScripts.py`    | Main script that connects to both servers and compares object definitions |
| `server1_definition.sql` | Definition retrieved from Server 1                                        |
| `server2_definition.sql` | Definition retrieved from Server 2                                        |
| `comparison_diff.txt`    | Unified diff showing differences between both definitions                 |

---

## Requirements

Python 3.8+

Install dependency:

```
pip install psycopg2-binary
```

---

## Configuration

Open `compareDBScripts.py` and configure the following variables.

### Database Connections

Use PostgreSQL DSN format.

```
conn_str_1 = "host=SERVER1 port=5432 dbname=DB user=USER password=PASSWORD"
conn_str_2 = "host=SERVER2 port=5432 dbname=DB user=USER password=PASSWORD"
```

### Object Selection

```
object_type = "function"   # function | view | table
object_name = "schema.object_name"
```

Examples:

```
object_type = "function"
object_name = "public.calculate_bill"
```

```
object_type = "view"
object_name = "analytics.daily_usage"
```

```
object_type = "table"
object_name = "public.customer_meter"
```

### Output Configuration

```
outputToFile = True
```

When enabled, the script writes:

* server definitions
* unified diff output

to files in the project directory.

---

## Running the Script

```
python compareDBScripts.py
```

Example output:

```
Server1 Hash: f74e0fcf47e45cf0beeccfb342202e39
Server2 Hash: 50917864a24289a624ca410b76c4b005
RESULT: Objects are DIFFERENT
```

If the hashes match, the objects are structurally identical.

---

## Viewing Differences

The script generates a unified diff in:

```
comparison_diff.txt
```

Diff symbols:

| Symbol | Meaning                      |
| ------ | ---------------------------- |
| `-`    | Line exists only in Server 1 |
| `+`    | Line exists only in Server 2 |
| ` `    | Line exists in both          |

Example:

```
- RETURN 10;
+ RETURN 20;
```

---

## Visual Comparison (Optional)

For easier reading, compare the two definition files using a visual diff tool.

### VS Code

```
code --diff server1_definition.sql server2_definition.sql
```

### Git

```
git diff --no-index server1_definition.sql server2_definition.sql
```

---

## How the Comparison Works

The script retrieves definitions using PostgreSQL system functions:

| Object    | Method Used                            |
| --------- | -------------------------------------- |
| Functions | `pg_get_functiondef()`                 |
| Views     | `pg_get_viewdef()`                     |
| Tables    | `information_schema` + catalog queries |

Only the **structural definition** is retrieved. The script deliberately excludes:

* GRANT statements
* Ownership
* ACL permissions

The definitions are hashed using **MD5** to determine equality.

---

## Limitations

Function comparison assumes unique function names per schema. If overloaded functions exist, the script may need modification to include the function signature.

Table comparison includes:

* Columns
* Indexes
* Constraints

But does not include:

* Triggers
* Rules
* Comments

---

## Summary

The tool provides a fast way to verify that database objects are identical across environments (development, staging, production) without noise from permission differences.
