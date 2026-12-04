# FlashProve: reproduction of paper Section 6.2

Commit: [9e2bdd8](https://github.com/anthropics/FlashProve/tree/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c).

The repository-qualified search returned 22 indexed files (raw response retained in search.json). All 22 files were retrieved at the pinned revision; 6342 source lines were examined for the same-line regular expression `accept\s*:=\s*fun\s+_\s+_\s+_\s*=>\s*true\b`. 36 matching lines were found. This was a targeted raw-line match, not a full lexical or elaborated scan; comments were not separately stripped and indexed blob hashes were not independently recomputed.

| File | Source lines | Matching lines | Locations |
|---|---:|---:|---|
| [lean/Run/ThinGuard.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Run/ThinGuard.lean) | 176 | 3 | 63, 66, 69 |
| [lean/Run/ThinBitsGuard.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Run/ThinBitsGuard.lean) | 200 | 3 | 66, 69, 72 |
| [lean/Run/ToyQ.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Run/ToyQ.lean) | 291 | 3 | 221, 224, 227 |
| [lean/Run/PlanQPage.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Run/PlanQPage.lean) | 175 | 2 | 66, 69 |
| [lean/Hiop/WholeTest.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Hiop/WholeTest.lean) | 227 | 2 | 101, 184 |
| [lean/Run/ToyX.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Run/ToyX.lean) | 232 | 1 | 121 |
| [lean/Run/OraclesH.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Run/OraclesH.lean) | 348 | 3 | 152, 155, 158 |
| [lean/Run/PlanQX.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Run/PlanQX.lean) | 391 | 1 | 259 |
| [lean/Johnson/LinkSim/SpecTests.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Johnson/LinkSim/SpecTests.lean) | 157 | 1 | 57 |
| [lean/Hiop/Seeded/Members.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Hiop/Seeded/Members.lean) | 214 | 1 | 94 |
| [lean/OnBytes/Prover/ToyWork.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/OnBytes/Prover/ToyWork.lean) | 575 | 2 | 154, 161 |
| [lean/Johnson/Prover/Print/ToyRun.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Johnson/Prover/Print/ToyRun.lean) | 361 | 2 | 116, 123 |
| [lean/Johnson/Top/Toy/Trivial.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Johnson/Top/Toy/Trivial.lean) | 280 | 1 | 72 |
| [lean/Johnson/LinkSim/SpecStopTests.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Johnson/LinkSim/SpecStopTests.lean) | 192 | 1 | 131 |
| [lean/Johnson/LinkSim/SpecFormTests.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Johnson/LinkSim/SpecFormTests.lean) | 241 | 1 | 77 |
| [lean/OnBytes/Tie/TestRecordToyCompiled.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/OnBytes/Tie/TestRecordToyCompiled.lean) | 340 | 1 | 160 |
| [lean/OnBytes/TypedOracleCompiler/Slice/SeedsT.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/OnBytes/TypedOracleCompiler/Slice/SeedsT.lean) | 172 | 1 | 125 |
| [lean/OnBytes/TypedOracleCompiler/Slice/EntryX.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/OnBytes/TypedOracleCompiler/Slice/EntryX.lean) | 214 | 1 | 129 |
| [lean/OnBytes/TypedOracleCompiler/Joined/ToyFile.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/OnBytes/TypedOracleCompiler/Joined/ToyFile.lean) | 528 | 2 | 183, 191 |
| [lean/OnBytes/TypedOracleCompiler/Slice/Plain3X.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/OnBytes/TypedOracleCompiler/Slice/Plain3X.lean) | 234 | 1 | 130 |
| [lean/OnBytes/TypedOracleCompiler/Slice/Plain3Strings.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/OnBytes/TypedOracleCompiler/Slice/Plain3Strings.lean) | 402 | 2 | 268, 272 |
| [lean/Johnson/TypedOracleCompiler/Joined/ToyLinksTie.lean](https://raw.githubusercontent.com/anthropics/FlashProve/9e2bdd8ff5bf9c62f18263d7dac189b0400b260c/lean/Johnson/TypedOracleCompiler/Joined/ToyLinksTie.lean) | 392 | 1 | 282 |

Each batch receipt contains surrounding source. For example, WholeTest.lean explicitly describes noRounds as a protocol that reads nothing and accepts. Several other files construct ambient or toy interfaces. These may be legitimate. None of the 36 candidates has been connected by an elaborated dependency path to a frozen advertised security claim. Confirmed headline-defect count is **unknown**, not 36 and not zero. The next step is to recover accepted security roots, inspect the actual intended acceptance contracts, and prove or disprove their transport.
