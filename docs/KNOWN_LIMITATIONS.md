# Open limitations

- The original scaled route has antenna, capacitance and transition exceptions. Track each distinct run in the physical reports. DRC and LVS success alone cannot establish fabrication readiness.
- Fixed-point bounds assume legal codes, aligned 16-element groups and at most 256 groups. Host handles padding, metadata validation and final tensor factors. No stochastic rounding, rowwise global scales or training transforms.
- The shared scaler stalls input for 16 cycles per 4×4 block. A 4×4 core stores 896 scaled sum bits alone. Broadcast fanout and serialized service warrant reassessment before 8×8 or 16×16.
- Bit accuracy is judged against the local arithmetic contract. Vendor accumulation order and private microarchitecture are outside scope.
- Disk limits may constrain tool choice and artifact retention. The working repository is in project/ under the supplied workspace. Run Git there. No remote configured.
