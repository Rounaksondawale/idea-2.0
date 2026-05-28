import os
import time
from datetime import datetime
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()


class AMLMemoryGraphEngine:

    def __init__(self):

        # =====================================
        # NEO4J CONNECTION
        # =====================================

        self.driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI"),
            auth=(
                os.getenv("NEO4J_USERNAME"),
                os.getenv("NEO4J_PASSWORD")
            )
        )

        # =====================================
        # CONFIG
        # =====================================

        self.POLL_INTERVAL = int(
            os.getenv("POLL_INTERVAL", 2)
        )

        self.FLOW_THRESHOLD = float(
            os.getenv("FLOW_THRESHOLD", 0.80)
        )

        self.MEMORY_EXPIRY_HOURS = int(
            os.getenv("MEMORY_EXPIRY_HOURS", 24)
        )

        # =====================================
        # STREAM MODE
        # =====================================

        self.engine_start_time = datetime.now()

        # =====================================
        # MEMORY GRAPH
        # =====================================

        # latest incoming flow memory
        self.last_incoming = {}

        # suspicious reachability
        self.reachability = {}

        # detected cycles
        self.cycles = []

        print("\n✅ AML MEMORY ENGINE STARTED")
        print(
            f"⚡ Stream mode from: "
            f"{self.engine_start_time}"
        )

    # =====================================
    # IGNORE OLD TRANSACTIONS
    # =====================================

    def initialize_stream_mode(self):

        print("\n⚡ INITIALIZING STREAM MODE")

        query = """
        MATCH ()-[t:TRANSACTION]->()

        WHERE t.processed IS NULL

        SET t.processed = true
        """

        with self.driver.session() as session:

            session.run(query)

        print("✅ Previous graph ignored")

    # =====================================
    # FETCH NEW TRANSACTIONS
    # =====================================

    def fetch_unprocessed_transactions(self):

        query = """
        MATCH (a:Account)-[t:TRANSACTION]->(b:Account)

        WHERE
            (
                t.processed IS NULL
                OR t.processed = false
            )

        RETURN
            a.account_no AS from_account,
            b.account_no AS to_account,
            t.amount AS amount,
            t.transaction_id AS transaction_id,
            t.timestamp AS timestamp,
            t.channel AS channel,
            t.transaction_type AS transaction_type

        ORDER BY t.timestamp ASC
        LIMIT 100
        """

        with self.driver.session() as session:

            result = session.run(query)

            return [
                record.data()
                for record in result
            ]

    # =====================================
    # MARK PROCESSED
    # =====================================

    def mark_processed(
        self,
        transaction_id
    ):

        query = """
        MATCH ()-[t:TRANSACTION {
            transaction_id:$transaction_id
        }]->()

        SET t.processed = true
        """

        with self.driver.session() as session:

            session.run(
                query,
                transaction_id=transaction_id
            )

    # =====================================
    # CLEAN OLD MEMORY
    # =====================================

    def cleanup_memory(self):

        current_time = time.time()

        expired_nodes = []

        for node, data in self.last_incoming.items():

            age = (
                current_time -
                data["unix_time"]
            )

            if age > (
                self.MEMORY_EXPIRY_HOURS * 3600
            ):

                expired_nodes.append(node)

        for node in expired_nodes:

            del self.last_incoming[node]

            print(
                f"🧹 Removed expired memory: {node}"
            )

    # =====================================
    # STORE REACHABILITY
    # =====================================

    def store_reachability(
        self,
        origin,
        receiver,
        path
    ):

        if origin not in self.reachability:

            self.reachability[origin] = {}

        if receiver not in self.reachability[origin]:

            self.reachability[origin][receiver] = []

        # avoid duplicates
        if path not in self.reachability[origin][receiver]:

            self.reachability[origin][receiver].append(path)

    # =====================================
    # CHECK CYCLE
    # =====================================

    def check_cycle(
        self,
        origin,
        receiver
    ):

        if receiver not in self.reachability:

            return False

        return (
            origin in
            self.reachability[receiver]
        )

    # =====================================
    # GET SUBCYCLES
    # =====================================

    def get_subcycles(
        self,
        origin,
        receiver
    ):

        subcycles = []

        if receiver in self.reachability:

            if origin in self.reachability[receiver]:

                paths = (
                    self.reachability[receiver][origin]
                )

                for p in paths:

                    cycle_path = p + [receiver]

                    subcycles.append(cycle_path)

        return subcycles

    # =====================================
    # SAVE ALERT NODE
    # =====================================

    def save_alert(
        self,
        cycle_path,
        amount
    ):

        query = """
        CREATE (:SuspiciousCycle {
            detected_at:$detected_at,
            amount:$amount,
            path:$path
        })
        """

        with self.driver.session() as session:

            session.run(
                query,
                detected_at=str(datetime.now()),
                amount=amount,
                path=" -> ".join(cycle_path)
            )

    # =====================================
    # PROCESS TRANSACTION
    # =====================================

    def process_transaction(self, tx):

        sender = str(
            tx["from_account"]
        )

        receiver = str(
            tx["to_account"]
        )

        amount = float(
            tx["amount"]
        )

        print("\n================================")
        print(
            f"💸 {sender} -> {receiver}"
        )

        print(f"₹{amount}")

        # =====================================
        # CHECK PREVIOUS FLOW MEMORY
        # =====================================

        if sender in self.last_incoming:

            previous = (
                self.last_incoming[sender]
            )

            incoming_amount = (
                previous["amount"]
            )

            origin = (
                previous["origin"]
            )

            previous_path = (
                previous["path"]
            )

            # =====================================
            # FLOW CONTINUITY
            # =====================================

            flow_ratio = (
                amount / incoming_amount
            )

            print(
                f"Flow Ratio: {flow_ratio:.2f}"
            )

            # =====================================
            # SUSPICIOUS FLOW
            # =====================================

            if flow_ratio >= self.FLOW_THRESHOLD:

                print(
                    "🚨 Suspicious Flow Preserved"
                )

                new_path = (
                    previous_path + [receiver]
                )

                # store memory graph
                self.store_reachability(
                    origin,
                    receiver,
                    new_path
                )

                print("\nPATH:")
                print(
                    " -> ".join(new_path)
                )

                # =====================================
                # CYCLE DETECTION
                # =====================================

                if self.check_cycle(
                    origin,
                    receiver
                ):

                    print(
                        "\n🚨 CYCLE DETECTED 🚨"
                    )

                    subcycles = (
                        self.get_subcycles(
                            origin,
                            receiver
                        )
                    )

                    if not subcycles:

                        subcycles = [
                            new_path + [origin]
                        ]

                    for cycle in subcycles:

                        self.cycles.append({

                            "origin": origin,

                            "path": cycle,

                            "amount": amount,

                            "detected_at":
                                str(datetime.now())
                        })

                        print("\n🔴 SUBCYCLE:")
                        print(
                            " -> ".join(cycle)
                        )

                        # save to neo4j
                        self.save_alert(
                            cycle,
                            amount
                        )

            else:

                print(
                    "✅ Normal Transaction"
                )

        else:

            print(
                "ℹ️ No previous incoming flow"
            )

        # =====================================
        # UPDATE MEMORY
        # =====================================

        self.last_incoming[receiver] = {

            "amount": amount,

            "origin": sender,

            "path": [sender, receiver],

            "unix_time": time.time()
        }

    # =====================================
    # MAIN LOOP
    # =====================================

    def run(self):

        while True:

            try:

                self.cleanup_memory()

                transactions = (
                    self.fetch_unprocessed_transactions()
                )

                if transactions:

                    print(
                        f"\n📦 "
                        f"{len(transactions)} "
                        f"NEW TRANSACTIONS"
                    )

                for tx in transactions:

                    self.process_transaction(tx)

                    self.mark_processed(
                        tx["transaction_id"]
                    )

                time.sleep(
                    self.POLL_INTERVAL
                )

            except Exception as e:

                print("\n❌ ENGINE ERROR")
                print(e)

                time.sleep(5)

    # =====================================
    # CLOSE
    # =====================================

    def close(self):

        self.driver.close()

        print("\n✅ ENGINE CLOSED")


# =====================================
# MAIN
# =====================================

def main():

    engine = AMLMemoryGraphEngine()

    # ignore old graph
    engine.initialize_stream_mode()

    try:

        engine.run()

    finally:

        engine.close()


if __name__ == "__main__":
    main()