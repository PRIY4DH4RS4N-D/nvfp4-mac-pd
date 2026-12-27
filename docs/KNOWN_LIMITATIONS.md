# Open limitations

- No EDA installation, verified reference model, RTL, simulation, layout, timing, physical verification or PPA evidence yet. Make is absent. Python venv bootstrapping is unverified.
- Fixed-point bounds assume legal codes, aligned 16-element groups and at most 256 groups. Host handles padding, metadata validation and final tensor factors. No stochastic rounding, rowwise global scales or training transforms.
- Shared scaler timing and register cost are unknown. A 4×4 core stores 896 scaled sum bits alone. Broadcast fanout and serialized service warrant reassessment before 8×8 or 16×16.
- Bit accuracy will be judged against the local arithmetic contract. Vendor accumulation order and private microarchitecture are outside scope.
- Disk limits may constrain tool choice and artifact retention. The working repository is in project/ under the supplied workspace. Run Git there. No remote configured.
