session.run("""
                MATCH (n)
                DETACH DELETE n
            """)