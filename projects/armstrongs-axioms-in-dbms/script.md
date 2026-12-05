---
title: Armstrong's Axioms in DBMS
topic: functional dependencies, logical implication, Armstrong's axioms, reflexivity, augmentation, transitivity, sound and complete inference systems, attribute closure, FD closure
audience: undergraduate computer science
aspect: 16:9
language: en
---

<!-- HOW THIS FILE WORKS
     Each "## N - Title" block is one section.
     The "> ANIM:" line is the brief `prompt2render scenes` storyboards against scenekit.
     Everything else is what YOU say. Write it in your own voice.

     Aim ~140 spoken words per minute; ~17 min total = ~2380 words
     across 10 section(s). This outline was AI-suggested -- add, remove or rename sections freely,
     and every section still needs real narration before you build.
-->

## 1 - How do we prove hidden database rules?
> ANIM: A relation table with columns A, B, C, D and a messy, tangled web of guessed functional dependency arrows between them.

When we design a relational database, we often look at a table and guess which columns determine the values of other columns. In a relation with columns A, B, C, and D, guessing dependencies leads to a tangled web of candidate rules. We might intuitively feel that knowing column A tells us column B, and knowing column B tells us column C, but intuition is not enough for rigorous database design. We need a formal way to prove whether a suspected rule logically follows from a known set of rules without having to inspect every possible row in the table. How do we bridge the gap between guessed dependencies and mathematically proven constraints?

## 2 - The Combinatorial Explosion of Data
> ANIM: A combinatorial tree showing why checking every tuple combination in relation R(A,B,C,D) to find implied dependencies fails at scale.

To test if a functional dependency holds, a naive approach would check every single pair of tuples in our relation containing attributes A, B, C, and D. If a table holds millions of rows, checking every possible combination of values creates a massive combinatorial explosion. As the number of tuples grows, the time required to scan every combination becomes computationally impossible. Furthermore, a database instance can change over time, meaning a rule that happens to hold true in our current data might fail tomorrow just by coincidence. We cannot rely on inspecting instance data alone to validate universal constraints. We need a purely logical system that guarantees a dependency holds across all possible instances, bypassing the trap of data enumeration entirely.

## 3 - Enter Armstrong's Axioms
> ANIM: A structural overview box highlighting the three core inference rules: Reflexivity, Augmentation, and Transitivity.

William Armstrong introduced a foundational set of inference rules that solve this problem completely. Instead of looking at database rows, we manipulate functional dependencies symbolically using a small set of axioms. These core rules are reflexivity, augmentation, and transitivity. Starting from a given set of functional dependencies, we can apply these axioms step by step to derive every single other dependency that is logically implied. This system allows us to generate the complete closure of our dependency set purely through formal deduction. By relying on these three rules, we guarantee absolute logical correctness without touching a single row of actual data.

## 4 - Axiom 1: Reflexivity
> ANIM: A Venn diagram showing attribute set Y nested inside set X, illustrating the trivial dependency AB -> A for relation R(A,B,C,D).

The first of these foundational rules is reflexivity. Reflexivity states that if a set of attributes Y is a subset of a set of attributes X, then X logically determines Y. Consider our relation containing attributes A, B, C, and D. If we take the combined attribute set containing A and B, any value of that set naturally determines its own subset A. This dependency is considered trivial because it is always true by definition, regardless of the actual data stored in the relation. While trivial dependencies seem simple, they form the bedrock starting point for deriving more complex relationships within our schema.

## 5 - Axiom 2: Augmentation
> ANIM: A derivation panel taking the base dependency A -> B and appending attribute C to both sides to dynamically output AC -> BC.

The second rule is augmentation. Augmentation allows us to add the same set of attributes to both sides of an existing functional dependency without breaking its truth. Suppose we start with the known base dependency where attribute A determines attribute B in our relation. If we augment both sides by appending attribute C, the resulting dependency states that the combined set containing A and C must determine the combined set containing B and C. In a database context, if knowing a customer identifier determines their address, then knowing both the customer identifier and their current order number will still determine both that same address and that same order number. Augmentation lets us expand existing rules while preserving their underlying logical implication.

## 6 - Axiom 3: Transitivity
> ANIM: A chain-link animation connecting A -> B and B -> C from our example set F, cleanly resulting in the derived dependency A -> C.

The third core rule is transitivity. Transitivity lets us chain functional dependencies together to uncover indirect relationships. Suppose our starting set of dependencies contains the rule where attribute A determines attribute B, and another rule where attribute B determines attribute C. Transitivity dictates that if A determines B, and B determines C, then A must also determine C. This allows us to cut out the intermediate step and establish a direct connection between the starting attribute and the final attribute. Through transitivity, we bridge separate pieces of schema knowledge into a unified, powerful deduction chain.

## 7 - Derived Rules: Union and Decomposition
> ANIM: A split-screen block showing how core axioms combine to merge A -> B and A -> C into A -> BC, and vice versa.

While the three primary axioms are sufficient on their own, we frequently use derived rules to simplify our proofs. Two of the most important derived rules are union and decomposition. Union allows us to combine separate dependencies that share the same left hand side. If attribute A determines B, and the same attribute A determines C, union lets us prove that A determines the combined set of B and C. Conversely, decomposition allows us to break a complex right hand side into smaller individual pieces. If attribute A determines the combined set of B and C, decomposition proves that A determines B independently, and A also determines C independently. These rules derive directly from repeated applications of augmentation and transitivity.

## 8 - Proving Pseudotransitivity
> ANIM: A step-by-step logical derivation block chaining A -> B and BC -> D using augmentation and transitivity to derive AC -> D.

We can use our core axioms to prove other helpful theorems, such as pseudotransitivity. Suppose we are given two dependencies in our schema, where attribute A determines attribute B, and the combined set containing B and C determines attribute D. We want to prove that the combined set containing A and C determines D. We begin by taking our first dependency and augmenting both sides with attribute C, yielding the new dependency where the set containing A and C determines the set containing B and C. Since we already know that the set containing B and C determines D, we can apply transitivity across these two statements. The intermediate terms cancel out, leaving us with the final proven dependency where the set containing A and C determines D.

## 9 - Soundness and Completeness
> ANIM: A matching diagram showing the set of 'Derivable FDs' perfectly overlapping the set of 'Semantically True FDs' with zero false positives.

How do we know that Armstrong's axioms are actually correct and sufficient for all database work? We evaluate an inference system based on two critical properties, which are soundness and completeness. Soundness means that every functional dependency we derive using the axioms is genuinely true in the real world, meaning the system never produces false positives. Completeness means that every functional dependency that is semantically implied by a set of rules can successfully be derived using the axioms, meaning the system leaves out no true positives. Because Armstrong's axioms are both sound and complete, we can trust that our symbolic derivations match reality with absolute mathematical precision.

## 10 - Recap and Finding Candidate Keys
> ANIM: A summary flowchart showing Reflexivity, Augmentation, and Transitivity feeding into a glowing 'Closure F+' box, ending with a prompt asking how to find minimal keys.

To summarize, reflexivity, augmentation, and transitivity form a complete system that allows us to generate the entire closure of a functional dependency set without scanning database tuples. By systematically applying these rules, we capture every logical constraint hiding within our relation schema. Knowing the complete set of valid functional dependencies unlocks the ability to analyze attribute closures and test for lossless joins. But having the full closure of every possible dependency can become overwhelmingly large. How do we efficiently compute the exact attributes needed to uniquely identify every tuple in our relation without generating every single implied rule?

