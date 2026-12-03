# Shard 028: Considerations

Source: `Plans/orchestrator-subagent-integration.md`

Source lines: L3575-L3582

Source SHA256: `afd8cee16f6889c50eeda590ab37631b4cf4a6787aa30b02b40e531c54dbe893`

---

## Considerations

1. **Performance:** Subagent detection should be cached, not recomputed every iteration
2. **Fallbacks:** Always have fallback subagents if detection fails
3. **Multiple Subagents:** Support parallel subagent invocation when appropriate
4. **Configuration Overrides:** Allow manual overrides for edge cases
5. **Language Detection:** Handle multi-language projects (e.g., Rust + TypeScript)
6. **Subagent Availability:** Check if subagent files exist before selection
