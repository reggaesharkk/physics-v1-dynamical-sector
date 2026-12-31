# Independent ARM64 replay — 13 December 2026

Source: 7f5b7215bb4c138451d97dccef0bd8c54a264c7d

Owner-executed Ubuntu/WSL verification:

- Original interval replay: 4/4 PASS.
- Runtime: 10.302 seconds.
- Bautin calculation: PASS.
- Independent tensor calculation: PASS.
- Robustness replay: 4/4 PASS.
- Precision increased to 256 bits after import.
- Taylor order increased to 34.

Imported constants retain their original enclosures.

Independent execution, not independent implementation
or end-to-end formal verification of the integrator.

Archived releases remain unchanged.
