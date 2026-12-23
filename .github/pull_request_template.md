## Summary

<!-- What changed and why? -->

## Type of change

- [ ] Bug fix
- [ ] New feature
- [ ] Documentation / benchmark update
- [ ] Target manifest / detection-rule update
- [ ] Refactor / maintenance

## Testing

<!-- Paste commands run and results. -->

- [ ] `blood check`
- [ ] `blood test`
- [ ] `blood lint src/*.blood`
- [ ] `blood build sherlock.main -o sherlock` (if binary behavior changed)

## Checklist

- [ ] README / docs updated for user-facing changes
- [ ] No secrets, proxy credentials, or private data in diff/logs
- [ ] `src/manifest.blood` regenerated via `python3 tools/gen_manifest.py` if manifest data changed (not hand-edited)
