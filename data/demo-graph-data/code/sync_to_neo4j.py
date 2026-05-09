import os
import asyncio
import json
from dotenv import load_dotenv
from supabase import acreate_client, AsyncClient
from neo4j import GraphDatabase

load_dotenv()

TABLES = ["accounts", "branchs", "customers", "products", "transactions"]

neo4j_driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI"),
    auth=(os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))
)

def handle_customers(event_type, record, old_record):
    with neo4j_driver.session() as session:
        if event_type == "INSERT":
            session.run("""
                CREATE (:Person {
                    person_id: $id,
                    name: $name,
                    declared_income: $income,
                    occupation: $occupation,
                    customer_since: $since
                })
            """,
            id=record["customer_id"],
            name=record["full_name"],
            income=float(record["declared_income"]) if record.get("declared_income") else 0,
            occupation=record.get("occupation"),
            since=str(record.get("customer_since"))
            )
            print(f"  ➕ Added Person node: {record['full_name']}")

        elif event_type == "UPDATE":
            session.run("""
                MATCH (p:Person {person_id: $id})
                SET p.name = $name,
                    p.declared_income = $income,
                    p.occupation = $occupation
            """,
            id=record["customer_id"],
            name=record["full_name"],
            income=float(record["declared_income"]) if record.get("declared_income") else 0,
            occupation=record.get("occupation")
            )
            print(f"  ✏️  Updated Person node: {record['full_name']}")

        elif event_type == "DELETE":
            session.run("""
                MATCH (p:Person {person_id: $id})
                DETACH DELETE p
            """, id=old_record["customer_id"])
            print(f"  🗑️  Deleted Person node: {old_record['customer_id']}")


def handle_branchs(event_type, record, old_record):
    with neo4j_driver.session() as session:
        if event_type == "INSERT":
            session.run("""
                MERGE (r:Region {region_name: $region})
                MERGE (c:Center {center_id: 'CENTER001'})
                MERGE (c)-[:HAS_REGION]->(r)
                MERGE (city:City {city_name: $city})
                MERGE (r)-[:HAS_CITY]->(city)
                MERGE (b:Branch {branch_id: $branch_id})
                SET b.branch_name = $branch_name
                MERGE (city)-[:HAS_BRANCH]->(b)
            """,
            branch_id=record["branch_id"],
            branch_name=record["branch_name"],
            city=record["city"],
            region=record["region"]
            )
            print(f"  ➕ Added Branch node: {record['branch_name']}")

        elif event_type == "UPDATE":
            session.run("""
                MATCH (b:Branch {branch_id: $branch_id})
                SET b.branch_name = $branch_name
            """,
            branch_id=record["branch_id"],
            branch_name=record["branch_name"]
            )
            print(f"  ✏️  Updated Branch node: {record['branch_name']}")

        elif event_type == "DELETE":
            session.run("""
                MATCH (b:Branch {branch_id: $branch_id})
                DETACH DELETE b
            """, branch_id=old_record["branch_id"])
            print(f"  🗑️  Deleted Branch: {old_record['branch_id']}")


def handle_accounts(event_type, record, old_record):
    with neo4j_driver.session() as session:
        if event_type == "INSERT":
            session.run("""
                MATCH (b:Branch {branch_id: $branch_id})
                CREATE (a:Account {
                    account_no: $account_no,
                    product_id: $product_id,
                    account_type: $account_type,
                    created_at: $created_at,
                    status: $status
                })
                CREATE (b)-[:HAS_ACCOUNT]->(a)
            """,
            account_no=record["account_id"],
            branch_id=record["branch_id"],
            product_id=record.get("product_id"),
            account_type=record.get("account_type"),
            created_at=str(record.get("created_date")),
            status=record.get("status")
            )
            session.run("""
                MATCH (p:Person {person_id: $customer_id})
                MATCH (a:Account {account_no: $account_no})
                MERGE (p)-[:OWNS]->(a)
            """,
            customer_id=record["customer_id"],
            account_no=record["account_id"]
            )
            print(f"  ➕ Added Account node: {record['account_id']}")

        elif event_type == "UPDATE":
            session.run("""
                MATCH (a:Account {account_no: $account_no})
                SET a.status = $status,
                    a.account_type = $account_type
            """,
            account_no=record["account_id"],
            status=record.get("status"),
            account_type=record.get("account_type")
            )
            print(f"  ✏️  Updated Account: {record['account_id']}")

        elif event_type == "DELETE":
            session.run("""
                MATCH (a:Account {account_no: $account_no})
                DETACH DELETE a
            """, account_no=old_record["account_id"])
            print(f"  🗑️  Deleted Account: {old_record['account_id']}")


def handle_transactions(event_type, record, old_record):
    with neo4j_driver.session() as session:
        if event_type == "INSERT":
            session.run("""
                MATCH (from:Account {account_no: $from_account})
                MATCH (to:Account {account_no: $to_account})
                CREATE (from)-[:TRANSACTION {
                    txn_id: $txn_id,
                    amount: $amount,
                    timestamp: $timestamp,
                    transaction_type: $type,
                    channel: $channel,
                    direction: $direction
                }]->(to)
            """,
            txn_id=record["transaction_id"],
            from_account=record["from_account_id"],
            to_account=record["to_account_id"],
            amount=float(record["amount"]),
            timestamp=str(record.get("timestamp")),
            type=record.get("transaction_type"),
            channel=record.get("channel"),
            direction=record.get("transaction_direction")
            )
            print(f"  ➕ Added Transaction: {record['transaction_id']} amount={record['amount']}")

        elif event_type == "DELETE":
            session.run("""
                MATCH ()-[t:TRANSACTION {txn_id: $txn_id}]->()
                DELETE t
            """, txn_id=old_record["transaction_id"])
            print(f"  🗑️  Deleted Transaction: {old_record['transaction_id']}")


TABLE_HANDLERS = {
    "customers": handle_customers,
    "branchs": handle_branchs,
    "accounts": handle_accounts,
    "transactions": handle_transactions,
}


async def main():
    supabase: AsyncClient = await acreate_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_KEY")
    )
    print("✅ Connected to Supabase")
    print("✅ Connected to Neo4j")

    subscribed_event = asyncio.Event()

    def handle_subscribe(status, err=None):
        print(f"STATUS: {status}")
        if "SUBSCRIBED" in str(status):
            subscribed_event.set()

    channel = supabase.channel("db-changes")
    for table in TABLES:
        channel.on_postgres_changes(
            event="*",
            schema="public",
            table=table,
            callback=lambda p: None
        )

    await channel.subscribe(handle_subscribe)
    print(f"⏳ Listening for realtime changes on: {TABLES}\n")

    await asyncio.wait_for(subscribed_event.wait(), timeout=15)
    print("✅ Fully subscribed — graph will update in realtime\n")

    if supabase.realtime._listen_task:
        supabase.realtime._listen_task.cancel()
        await asyncio.sleep(0.5)

    ws = supabase.realtime._ws_connection
    async for raw_msg in ws:
        data = json.loads(raw_msg)
        if data.get("event") == "postgres_changes":
            payload = data.get("payload", {}).get("data", {})
            errors = payload.get("errors")
            if errors:
                print(f"❌ ERROR: {errors}")
                continue

            event_type = payload.get("type")        # INSERT / UPDATE / DELETE
            table = payload.get("table")
            record = payload.get("record", {})
            old_record = payload.get("old_record", {})

            print(f"📡 {event_type} on '{table}'")

            handler = TABLE_HANDLERS.get(table)
            if handler:
                handler(event_type, record, old_record)
            else:
                print(f"  ⚠️  No handler for table: {table}")

asyncio.run(main())