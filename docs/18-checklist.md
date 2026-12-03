# Harness review checklist

Ten questions to ask of any agent harness, including this one.

1. **Can you state the prompt's contracts in five lines?** If not, it is a
   procedure manual, and procedures rot.
2. **How many tools does the model choose between, and what do their schemas
   cost per turn?** Multiply by turns; that is the overhead.
3. **Who chooses the timeout, and what happens to the orphaned children?**
4. **What happens to old turns - clipped, summarised, or deleted?** Can you
   measure what was lost?
5. **Is cost visible to the model, in the context, per turn?** A dashboard is
   not an observation.
6. **What is enforced versus suggested?** Anything only suggested is not a
   control.
7. **Can you reproduce a run from its inputs alone?** If not, "it got better"
   is a story.
8. **Does a blocked command end the run?** It should.
9. **What is the stop reason distribution?** `stalled` and `max_turns` tell you
   more than any benchmark.
10. **Can you change one axis and re-run?** If a harness cannot be ablated, it
   cannot be evaluated - only admired.
