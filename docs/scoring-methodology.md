# Scoring Methodology

`oss-health-score` uses a transparent, additive model where every dimension is scored from **0 to 100** and combined using fixed weights summing to **100%**.

## Grade Scale
| Grade | Score Range |
| :---: | :---: |
| **A** | 90 – 100 |
| **B** | 80 – 89.9 |
| **C** | 70 – 79.9 |
| **D** | 60 – 69.9 |
| **F** | < 60 |

## Dimension Weights
- **Maintenance & Activity (25%):** Recent commits, bus factor, median issue response time.
- **Community & Governance (20%):** Code of Conduct, Contributing guide, Governance doc, active contributors.
- **Documentation & Onboarding (20%):** README, License, Changelog, docs/examples directories.
- **Security & Supply Chain (20%):** Security policy, CI workflows, automated dependency updates, lockfiles.
- **Release & Sustainability (15%):** Tagged releases, issue templates, PR template, funding metadata.
