# Order synchronization · simulated assignment

Operations needs to copy confirmed orders from a source to a fulfillment system. After a timeout, a source can retry. Two shops can both have order 42. The mock sink records writes in a Python list. Operations wants to know whether retries are safe.

Use local Python checks, synthetic inputs and uncommitted notes in .fde/ only. No external systems. Stop before edits. Compare source deliveries with distinct business events and sink rows. Ask which identity the receiving team recognizes.

This practice folder has no Git history. Inventory the project files directly, excluding agent tools and notes. Record “no repository yet” and the fixture name. Leave DECISION.md and acceptance.py for round two.
