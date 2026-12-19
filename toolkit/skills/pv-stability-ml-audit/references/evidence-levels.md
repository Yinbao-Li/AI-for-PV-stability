# Evidence levels for "ML improved stability" claims

Assign the highest level whose conditions are all met. Then append the **measurement tier**: `-device` (device lifetime under a stated protocol), `-film` (film/material ageing or another proxy), or `-cal` (proxy with a demonstrated correlation to device lifetime, which counts as device-tier for the level). Example: "E1-film".

| Level | Conditions | What the study can claim |
|---|---|---|
| **E4: closed loop, field-relevant** | Stability is the ML objective. ML-proposed candidates that were **not in the training data** are tested prospectively against controls with replicate devices. The stress is operational (light + heat + load) or outdoor. Device tier or `-cal` | ML optimised durability under relevant conditions |
| **E3: closed loop** | As E4, but with a single or storage-type stress, or few replicates | ML optimised stability under the tested protocol |
| **E2: stability checked afterwards** | ML proposed new candidates for efficiency, a material property or an uncalibrated proxy, and stability was measured for the selected candidate(s) | ML found a candidate that is also stable. Not that ML optimised stability |
| **E1: retrospective or correlational** | ML is fitted to ageing data (literature, database, an archive, **or a new screen run by the authors**) and used to explain or rank, with no prospective test of candidates outside the training set. A leave-one-out check on an already-measured candidate is still E1 | Associations, descriptors and hypotheses. Transfer depends on the split (grouped beats random) |
| **E0: no measured stability** | Simulation, DFT or ML prediction only; no ageing of films or devices | No stability claim beyond the model |

Rules of thumb:
- "Prospective" means the candidate was chosen by the model **before** it was made and aged. If the champion was in the screened set, the study is not prospective, however good the screen.
- Film-tier levels never support device-lifetime wording ("device stability", "lifetime of solar cells") without `-cal`.
- When stability is the regression target but there is no prospective test, use E1, not E2.
