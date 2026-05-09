import os
import psycopg2
from dotenv import load_dotenv
from neo4j import GraphDatabase
from supabase import create_client

load_dotenv()

class FinancialIntelligenceGraph:

    def __init__(self):

        self.supabase = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_KEY")
        )

        self.pg_conn = psycopg2.connect(
            os.getenv("DATABASE_URL")
        )

        self.neo4j_driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI"),
            auth=(
                os.getenv("NEO4J_USERNAME"),
                os.getenv("NEO4J_PASSWORD")
            )
        )

        print("✅ All databases connected")

    def close(self):

        self.pg_conn.close()
        self.neo4j_driver.close()

        print("✅ Connections closed")

    def build_graph(self):

        with self.neo4j_driver.session() as session:

            # DELETE OLD GRAPH
            session.run("""
                MATCH (n)
                DETACH DELETE n
            """)

            # CREATE CENTER NODE
            session.run("""
                CREATE (:Center {
                    center_id:'CENTER001',
                    center_name:'India Banking Network'
                })
            """)

            cur = self.pg_conn.cursor()

            # =========================
            # REGIONS
            # =========================
            cur.execute("""
                SELECT DISTINCT region
                FROM branchs
                WHERE region IS NOT NULL
            """)

            regions = cur.fetchall()

            for region in regions:

                session.run("""
                    MATCH (c:Center {center_id:'CENTER001'})

                    MERGE (r:Region {
                        region_name:$region
                    })

                    MERGE (c)-[:HAS_REGION]->(r)
                """,
                region=region[0]
                )

            # =========================
            # CITIES
            # =========================
            cur.execute("""
                SELECT DISTINCT city, region
                FROM branchs
                WHERE city IS NOT NULL
            """)

            cities = cur.fetchall()

            for city in cities:

                session.run("""
                    MATCH (r:Region {
                        region_name:$region
                    })

                    MERGE (c:City {
                        city_name:$city
                    })

                    MERGE (r)-[:HAS_CITY]->(c)
                """,
                city=city[0],
                region=city[1]
                )

            # =========================
            # BRANCHES
            # =========================
            cur.execute("""
                SELECT branch_id,
                       branch_name,
                       city,
                       region
                FROM branchs
            """)

            branches = cur.fetchall()

            for branch in branches:

                session.run("""
                    MATCH (c:City {
                        city_name:$city
                    })

                    MERGE (b:Branch {
                        branch_id:$branch_id
                    })

                    SET b.branch_name = $branch_name

                    MERGE (c)-[:HAS_BRANCH]->(b)
                """,
                branch_id=branch[0],
                branch_name=branch[1],
                city=branch[2]
                )

            # =========================
            # CUSTOMERS
            # =========================
            cur.execute("""
                SELECT customer_id,
                       full_name,
                       declared_income,
                       occupation,
                       customer_since
                FROM customers
            """)

            customers = cur.fetchall()

            for customer in customers:

                session.run("""
                    CREATE (:Person {
                        person_id:$id,
                        name:$name,
                        declared_income:$income,
                        occupation:$occupation,
                        customer_since:$since
                    })
                """,
                id=customer[0],
                name=customer[1],
                income=float(customer[2]) if customer[2] else 0,
                occupation=customer[3],
                since=str(customer[4])
                )

            # =========================
            # ACCOUNTS
            # =========================
            cur.execute("""
                SELECT account_id,
                       branch_id,
                       product_id,
                       account_type,
                       customer_id,
                       created_date,
                       status
                FROM accounts
            """)

            accounts = cur.fetchall()

            for acc in accounts:

                session.run("""
                    MATCH (b:Branch {
                        branch_id:$branch_id
                    })

                    CREATE (a:Account {
                        account_no:$account_no,
                        product_id:$product_id,
                        account_type:$account_type,
                        created_at:$created_at,
                        status:$status
                    })

                    CREATE (b)-[:HAS_ACCOUNT]->(a)
                """,
                account_no=acc[0],
                branch_id=acc[1],
                product_id=acc[2],
                account_type=acc[3],
                created_at=str(acc[5]),
                status=acc[6]
                )

            # PERSON OWNS ACCOUNT
            for acc in accounts:

                session.run("""
                    MATCH (p:Person {
                        person_id:$customer_id
                    })

                    MATCH (a:Account {
                        account_no:$account_no
                    })

                    CREATE (p)-[:OWNS]->(a)
                """,
                customer_id=acc[4],
                account_no=acc[0]
                )

            # =========================
            # TRANSACTIONS
            # =========================
            cur.execute("""
                SELECT transaction_id,
                       from_account_id,
                       to_account_id,
                       amount,
                       transaction_type,
                       timestamp,
                       channel,
                       transaction_direction
                FROM transactions
            """)

            transactions = cur.fetchall()

            for tx in transactions:

                session.run("""
                    MATCH (from:Account {
                        account_no:$from_account
                    })

                    MATCH (to:Account {
                        account_no:$to_account
                    })

                    CREATE (from)-[:TRANSACTION {
                        txn_id:$txn_id,
                        amount:$amount,
                        timestamp:$timestamp,
                        transaction_type:$type,
                        channel:$channel,
                        direction:$direction
                    }]->(to)
                """,
                txn_id=tx[0],
                from_account=tx[1],
                to_account=tx[2],
                amount=float(tx[3]),
                timestamp=str(tx[5]),
                type=tx[4],
                channel=tx[6],
                direction=tx[7]
                )

            cur.close()

            print("✅ FINANCIAL INTELLIGENCE GRAPH CREATED")


def main():

    graph = FinancialIntelligenceGraph()

    graph.build_graph()

    graph.close()


if __name__ == "__main__":
    main()