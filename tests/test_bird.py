"""BIRD real-data check: SQL shape filter and plan sizes on a toy database."""
import sqlite3

from ijoin.bird import parse, plan_sizes


def test_parse_keeps_plain_count_joins():
    p = parse("SELECT COUNT(T1.id) FROM a AS T1 INNER JOIN b AS T2 ON T1.id = T2.a_id "
              "WHERE T1.x = 'u v' AND T2.y BETWEEN 1 AND 5")
    assert p and p["order"] == ["T1", "T2"] and p["joins"] == [("T1", "id", "T2", "a_id")]
    assert [a for _, a in p["preds"]] == [["T1"], ["T2"]]


def test_parse_rejects_other_shapes():
    for sql in ["SELECT T1.x FROM a AS T1 INNER JOIN b AS T2 ON T1.id = T2.a_id",            # not COUNT
                "SELECT COUNT(*) FROM a",                                                    # one table
                "SELECT COUNT(T1.id) FROM a AS T1 LEFT JOIN b AS T2 ON T1.id = T2.a_id",     # outer join
                "SELECT COUNT(T1.id) FROM a AS T1 JOIN b AS T2 ON T1.id = T2.a_id WHERE T1.x = 1 OR T2.y = 2",
                "SELECT COUNT(T1.id) FROM a AS T1 JOIN a AS T2 ON T1.id = T2.id",            # self-join
                "SELECT COUNT(id) FROM a AS T1 JOIN b AS T2 ON T1.id = T2.a_id WHERE x = 1",  # unqualified
                "SELECT COUNT(T1.id) FROM a AS T1 JOIN b AS T2 ON T1.id = T2.a_id WHERE T1.id IN (SELECT 1)"]:
        assert parse(sql) is None, sql


def test_plan_sizes_push_filters_down():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE a (id, x)")
    con.execute("CREATE TABLE b (a_id, y)")
    con.executemany("INSERT INTO a VALUES (?, ?)", [(i, "k" if i < 3 else "z") for i in range(10)])
    con.executemany("INSERT INTO b VALUES (?, ?)", [(i % 10, i) for i in range(40)])
    p = parse("SELECT COUNT(T1.id) FROM a AS T1 JOIN b AS T2 ON T1.id = T2.a_id WHERE T1.x = 'k' AND T2.y < 20")
    s = plan_sizes(con, p)
    assert s["filtered_rows"] == {"a": 3, "b": 20}
    assert s["join_out"] == 6
    assert s["M_min"] == 6 and s["M_surface"] == 6 and s["M_max"] == 20
