# Exact numerical counterexamples to the original RH geometry model

**Finding:** the preserved archive's `geoDegenerate` does not implement the
ordinary mixed intersection pairing, even on an explicit rank-three integer
divisor lattice. Its nef predicate also accepts a negative-degree divisor on
a dimension-one model. These are failures of external geometric contracts, not
contradictions in the declared Lean structure or proof of terminal RH invalidity.

Audit target: [preserved commit dfb571ff](https://github.com/homeowmorphism/riemann-hypothesis-original/tree/dfb571ff830b527224f1af09b00c7cccfc3b7ab3).
The [root-to-model witness](rh-original-geometry-witness.md) identifies 21
explicit source-body references from the terminal theorem to the model.
This audit adds exact arithmetic and consumer checks.

## Numerical falsification

The [actual source](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/src/Formalism/LocalToGlobal/LatticeGeometry/Inhabited.lean#L241-L264)
computes the intersection of a tuple by taking only its first divisor and
applying the diagonal flag degree to it, for any positive dimension. The
[declared interface](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/src/Formalism/LocalRingCardinality/DataDIV.lean#L45-L49)
does not require symmetry, multilinearity or nef-degree nonnegativity.

Specialize the general model to a single embedding index, `Tau = Unit`.
For rank 3 its dimension is 3. Let d = (2,1,0) and z = (0,0,0). The exact
integer coefficient sum in `degFlZ` gives:

| Necessary ordinary mixed-intersection law | Exact surrogate result |
|---|---|
| I(d,z,z) = 0 | I(d,z,z) = 6 |
| I(d,z,z) = I(z,d,z) | 6 ≠ 0 |
| I(2d,z,z) = 2I(d,z,z) | 48 ≠ 12 |

For rank 2 the dimension is 1. The vector (0,1) has degree -1, yet its
`nef` predicate is True. On an ordinary projective curve a nef divisor
must have nonnegative degree.

These numbers are independently computed via exact permutation signs and
multinomial coefficients of the source polynomial, not from a hard-coded
Weyl-degree theorem. The tests separately compare the coefficient computation
against the rational Weyl product over 155 weight vectors of rank 1–3.

## Trace to actual consumers: what was and was not falsified

| Source declaration | Observed source use |
|---|---|
| `geoOver_stages`, `graft` | Construct the surrogate while retaining nongeometry numerical data (including MjH, jM, qv, logLam, kapR). |
| `algDegenerate.degA` | Calls intersection on a constant tuple, so it computes a diagonal degree. |
| `MumfordU`, `chern_linRoot_pow`, `mumfordU_fl` | Use only a constant tuple; these equalities are not refuted by the mixed-slot witness. |
| `WPt.exists_pinned_spectral_data_compatible` | Passes q.x.div.geo into the spectral record. |
| `SpectralDataCompatible`, `TiedDataSKAlt` | Retain the geometry field in a record. |
| `rankTiesF_of_C2S_alt` | Explicitly projects T.cols, not the mixed intersection. |
| `gTiedF_of_C2S_alt` | Explicitly projects T.g, not the mixed intersection. |

The trace exposes why a geometry witness alone does not yet invalidate the
terminal theorem: a record can carry underconstrained geometry and still
contain independent, mathematically useful information. The named consumers
above do not establish that an invalid mixed intersection is used to infer
a false RH-critical numerical statement. This is not a complete dependency
graph and does not establish independence of the rest of the proof.

The falsification criterion remains: locate an RH-critical inference
specifically requiring a failed external contract, test whether the precise
formal assumption is supplied elsewhere, and demonstrate a false conclusion
or invalid interpretation at that inference. Alternatively, demonstrate a
mismatch with the authentic target or a kernel-check failure. Neither has
been established here.

## Reproduction

```sh
python rh_intersection_witness.py --git /path/to/original.git
RH_SOURCE_SNAPSHOT=/path/to/pinned/snapshot python -m unittest discover -s tests
```

The committed receipt verifies 12 exact upstream Git blobs and 34 source
anchors. The original-source workflow reruns the witness after fetching the
pinned revision. The calculation is a standalone Python evaluation of a
small source formula; no original Lean kernel replay is claimed.
