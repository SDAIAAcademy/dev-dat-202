"""Figures for the decks' parallel example: the marketplace's buyer support desk.

    python labs/_tools/slide_examples.py            every section
    python labs/_tools/slide_examples.py fanout     one section: bridge, types, fanout, spine, reconcile, rollup, wilson, paired

The slides teach on this example before each lab, so no slide shows a figure the labs ask
participants to find. The support desk is part of the same case organisation; its data is
synthetic, made here from a fixed seed, and never written to disk. Every number a deck quotes
about the desk comes from this script's output.
"""
from __future__ import annotations

import math
import random
import sys
from datetime import datetime, timedelta

import duckdb

SEED = 4040


def desk() -> duckdb.DuckDBPyConnection:
    """Tickets (TCK-), their messages and goodwill credits, March and April 2026, UTC times."""
    rnd = random.Random(SEED)
    tickets, messages, credits = [], [], []
    start = datetime(2026, 2, 26)
    m_id = 0
    for i in range(1, 1601):
        opened = start + timedelta(minutes=rnd.randint(0, 64 * 24 * 60))
        queue = rnd.choices(["Q1", "Q2", "Q3"], [0.5, 0.3, 0.2])[0]
        kind = rnd.choices(["real", "spam", "test"], [0.9, 0.06, 0.04])[0]
        status = "resolved" if rnd.random() < 0.88 else "open"
        resolved = opened + timedelta(hours=rnd.randint(1, 96)) if status == "resolved" else None
        tickets.append((f"TCK-{i:05d}", queue, opened, resolved, status, kind == "spam", kind == "test"))
        for _ in range(rnd.choices([1, 2, 3, 4, 5], [0.25, 0.3, 0.2, 0.15, 0.1])[0]):
            m_id += 1
            messages.append((f"MSG-{m_id:06d}", f"TCK-{i:05d}", opened + timedelta(minutes=rnd.randint(0, 600))))
        if status == "resolved" and kind == "real" and rnd.random() < 0.12:
            credits.append((f"TCK-{i:05d}", round(rnd.uniform(5, 60), 2), resolved))
    con = duckdb.connect()
    con.execute("create table tickets (ticket_id varchar, queue varchar, opened_at timestamp, resolved_at timestamp,"
                " status varchar, is_spam boolean, is_test boolean)")
    con.executemany("insert into tickets values (?, ?, ?, ?, ?, ?, ?)", tickets)
    con.execute("create table messages (message_id varchar, ticket_id varchar, sent_at timestamp)")
    con.executemany("insert into messages values (?, ?, ?)", messages)
    con.execute("create table credits (ticket_id varchar, amount decimal(18, 2), granted_at timestamp)")
    con.executemany("insert into credits values (?, ?, ?)", credits)
    return con


def one(con, sql: str):
    return con.execute(sql).fetchone()[0]


def bridge(con) -> None:
    print("== bridge: 'tickets resolved in March 2026', three dashboards")
    local = "cast(resolved_at + interval 3 hour as date)"
    steps = [
        ("D0 support desk: real tickets, resolved, local month",
         f"select count(*) from tickets where status = 'resolved' and not is_spam and not is_test and date_trunc('month', {local}) = date '2026-03-01'"),
        ("D1 keep spam",
         f"select count(*) from tickets where status = 'resolved' and not is_test and date_trunc('month', {local}) = date '2026-03-01'"),
        ("D2 month by UTC (this is the quality dashboard)",
         "select count(*) from tickets where status = 'resolved' and not is_test and date_trunc('month', resolved_at) = date '2026-03-01'"),
        ("D3 keep test tickets",
         "select count(*) from tickets where status = 'resolved' and date_trunc('month', resolved_at) = date '2026-03-01'"),
        ("D4 count rows after joining messages (this is the staffing dashboard)",
         "select count(*) from tickets t join messages m using (ticket_id) where status = 'resolved' and date_trunc('month', resolved_at) = date '2026-03-01'"),
    ]
    prev = None
    for name, sql in steps:
        v = one(con, sql)
        print(f"  {name:72} {v:6d}" + ("" if prev is None else f"   step {v - prev:+d}"))
        prev = v


def types(con) -> None:
    print("== metric types on the desk, March 2026 (local month)")
    base = "from tickets where not is_spam and not is_test"
    opened = one(con, f"select count(*) {base} and date_trunc('month', cast(opened_at + interval 3 hour as date)) = date '2026-03-01'")
    resolved = one(con, f"select count(*) {base} and status = 'resolved' and date_trunc('month', cast(resolved_at + interval 3 hour as date)) = date '2026-03-01'")
    print(f"  simple   tickets_opened                {opened}")
    print(f"  simple   tickets_resolved              {resolved}")
    print(f"  ratio    resolved / opened             {resolved / opened:.3f}")
    print(f"  derived  backlog change = opened - resolved   {opened - resolved:+d}")
    days = con.execute(f"""select d, sum(n) over (order by d) from (select cast(opened_at + interval 3 hour as date) as d, count(*) as n
                           {base} group by 1) where d between date '2026-03-01' and date '2026-03-03' order by d""").fetchall()
    print("  cumulative tickets_opened, running total from 1 March:")
    for d, n in days:
        print(f"    {d}  {int(n)}")
    avg_of_ratio = con.execute(f"""select avg(r) from (select queue, count(*) filter (where status = 'resolved') * 1.0 / count(*) as r
                                   {base} and date_trunc('month', cast(opened_at + interval 3 hour as date)) = date '2026-03-01' group by queue)""").fetchone()[0]
    ratio_of_sums = con.execute(f"""select count(*) filter (where status = 'resolved') * 1.0 / count(*)
                                    {base} and date_trunc('month', cast(opened_at + interval 3 hour as date)) = date '2026-03-01'""").fetchone()[0]
    print(f"  share resolved, of tickets opened in March: average of the three queues' ratios {avg_of_ratio:.4f}; ratio of the sums {ratio_of_sums:.4f}")


def fanout(con) -> None:
    print("== fan-out: goodwill credits, March 2026 (UTC month, for brevity)")
    right = one(con, "select sum(amount) from credits where date_trunc('month', granted_at) = date '2026-03-01'")
    wrong = one(con, "select sum(c.amount) from credits c join messages m using (ticket_id) where date_trunc('month', granted_at) = date '2026-03-01'")
    n_c = one(con, "select count(*) from credits where date_trunc('month', granted_at) = date '2026-03-01'")
    n_j = one(con, "select count(*) from credits c join messages m using (ticket_id) where date_trunc('month', granted_at) = date '2026-03-01'")
    print(f"  credits at credit grain: {n_c} rows, total {right:,.2f}")
    print(f"  after joining messages:  {n_j} rows, total {wrong:,.2f}  ({wrong / right:.2f} times)")
    k = con.execute("select count(*), count(distinct ticket_id) from (select c.ticket_id from credits c join messages m using (ticket_id))").fetchone()
    print(f"  grain test after the join: count(*) {k[0]}, count(distinct ticket_id) {k[1]}")


def spine(con) -> None:
    print("== time spine: goodwill credits of queue Q3 by local day, 1 to 10 March 2026")
    rows = dict(con.execute("""select cast(c.granted_at + interval 3 hour as date), sum(c.amount) from credits c
                               join tickets t using (ticket_id) where t.queue = 'Q3' group by 1""").fetchall())
    d = datetime(2026, 3, 1).date()
    for _ in range(10):
        v = rows.get(d)
        print(f"  {d}  {'no row' if v is None else f'{v:,.2f}'}")
        d += timedelta(days=1)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def wilson_section(_con=None) -> None:
    print("== Wilson 95% intervals (the support desk's ticket-routing model, a parallel example)")
    for k, n in ((19, 20), (20, 20), (38, 40), (95, 100)):
        lo, hi = wilson(k, n)
        print(f"  {k:3d} of {n:3d}: observed {k / n:.0%}, interval {lo:.1%} to {hi:.1%}")


def paired(_con=None) -> None:
    print("== paired comparison, simulated: two routing systems on the same 40 tickets")
    rnd = random.Random(SEED + 1)
    a = [rnd.random() < 0.70 for _ in range(40)]
    b = [x or rnd.random() < 0.55 for x in a]
    b = [y if rnd.random() > 0.05 else not y for y in b]
    t = {(x, y): 0 for x in (True, False) for y in (True, False)}
    for x, y in zip(a, b):
        t[(x, y)] += 1
    print(f"  A correct {sum(a)} of 40; B correct {sum(b)} of 40")
    print(f"  both right {t[(True, True)]}, only A {t[(True, False)]}, only B {t[(False, True)]}, both wrong {t[(False, False)]}")


def reconcile(con) -> None:
    print("== reconciliation test: resolved tickets by local month, mart against source")
    con.execute("""create or replace view fct_tickets as select * from tickets where not is_test""")
    con.execute("""create or replace view fct_tickets_broken as select * from tickets""")
    src = """select date_trunc('month', cast(resolved_at + interval 3 hour as date)) as m, count(*) as n from tickets
             where status = 'resolved' and not is_test group by 1"""
    for name in ("fct_tickets", "fct_tickets_broken"):
        mart = f"""select date_trunc('month', cast(resolved_at + interval 3 hour as date)) as m, count(*) as n from {name}
                   where status = 'resolved' group by 1"""
        bad = con.execute(f"""select coalesce(s.m, t.m), s.n, t.n from ({src}) s full join ({mart}) t on s.m = t.m
                              where coalesce(s.n, -1) <> coalesce(t.n, -1) order by 1""").fetchall()
        print(f"  {name}: {len(bad)} months differ")
        for m, a, b in bad:
            print(f"    {m:%Y-%m}: source {a}, mart {b}")


def rollup(con) -> None:
    print("== rollup: credits by local day and queue")
    con.execute("""create or replace table rollup_credits_day_queue as select cast(c.granted_at + interval 3 hour as date) as day,
                   t.queue, sum(c.amount) as credits from credits c join tickets t using (ticket_id) group by 1, 2""")
    n_detail = one(con, "select count(*) from credits") + one(con, "select count(*) from tickets")
    n_roll = one(con, "select count(*) from rollup_credits_day_queue")
    a = one(con, "select sum(amount) from credits where date_trunc('month', cast(granted_at + interval 3 hour as date)) = date '2026-03-01'")
    b = one(con, "select sum(credits) from rollup_credits_day_queue where date_trunc('month', day) = date '2026-03-01'")
    print(f"  rows in the tables read: detail {n_detail:,}; rollup {n_roll:,}")
    print(f"  March credits: detail {a:,.2f}; rollup {b:,.2f}")
    d = one(con, """select sum(n) from (select cast(sent_at + interval 3 hour as date) as day, count(distinct ticket_id) as n from messages
                    group by 1) where date_trunc('month', day) = date '2026-03-01'""")
    m = one(con, """select count(distinct ticket_id) from messages
                    where date_trunc('month', cast(sent_at + interval 3 hour as date)) = date '2026-03-01'""")
    print(f"  tickets with a message in March: daily distinct counts added up {d:,}; distinct over the month {m:,}")


SECTIONS = {"bridge": bridge, "types": types, "fanout": fanout, "spine": spine, "wilson": wilson_section, "paired": paired, "reconcile": reconcile, "rollup": rollup}

if __name__ == "__main__":
    con = desk()
    for name in sys.argv[1:] or list(SECTIONS):
        SECTIONS[name](con)
