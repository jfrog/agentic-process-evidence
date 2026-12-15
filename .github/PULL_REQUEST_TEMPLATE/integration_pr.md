<!--
Template for integration contributions. See "Contributing an integration" in CONTRIBUTING.md.
Use it by adding ?template=integration_pr.md to the PR creation URL.
-->

## Integration

- **Name:** <!-- <Integration_name> -->
- **Project link:** <!-- URL of the integrated tool or project -->
- **Folder:** `integrations/<Integration_name>/`

## Summary

<!-- One or two sentences: what this integration does and why it is useful. -->

## Structure checklist

This PR adds a single folder, `integrations/<Integration_name>/`. Only `README.md` is required; every other folder is optional.

```
integrations/<Integration_name>/
├── README.md
├── Agent_Runtime_Tool/     [optional]
├── Evidence_Predicate/     [optional]
└── Gate/                   [optional]
```

- [ ] `README.md` is included
- [ ] `Agent_Runtime_Tool/` is included, or not applicable
- [ ] `Evidence_Predicate/` is included, or not applicable
- [ ] `Gate/` is included, or not applicable
- [ ] Each included component folder follows the layout below
  - `examples/` with `example_1`, `example_2`, `example_3` (`.md` or `.json`, all optional)
  - `spec.md` (optional): the specification of the component
  - `mapping.md` (optional): how the component maps to the standard

## README.md checklist

- [ ] **Links to the project**: where the integrated tool or project lives
- [ ] **What it is good for**
  - [ ] Problem statement
  - [ ] Usage flows
  - [ ] Relevant regulations
- [ ] **How to integrate**
  - [ ] Prerequisites
  - [ ] Touched elements (runtime / logs / evidence / gates)
  - [ ] Technical integration: the points of integration
  - [ ] Recommended lifecycle
- [ ] **Integration contents**: what is where in this folder

## Other

- [ ] This PR changes only the new integration folder. Any change to the standard itself (`spec/*`) has been discussed in an issue first.
- [ ] I have signed the [JFrog CLA](https://jfrog.com/cla/).

## Notes for reviewers

<!-- Anything reviewers should know: open questions, limitations, how you tested the integration. -->
 
 