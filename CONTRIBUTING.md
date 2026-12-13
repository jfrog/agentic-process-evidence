# Contributing to Agentic Process Evidence Standard

Thanks for your interest. This repository offers a standard for attesting and logging on agnetic processes affecting high risk operations or systems.

## Contributor License Agreement (CLA)

Before your first contribution can be merged you must sign the
[JFrog Contributor License Agreement](https://jfrog.com/cla/). This is a
one-time requirement per contributor; the CLAssistant bot will comment on your
first PR with the signing link, and the `cla` check gates the merge.

## Contributing
- Spec changes (anything that alters the standard itself — spec/*): please open an issue to discuss the proposal first. Once there's agreement, a maintainer lands the change. This keeps the spec consistent and gives every change a clear rationale on record.
- Everything else (examples, tooling, reference implementations, documentation, typo and link fixes): pull requests are welcome — just open one.

Not sure which bucket your idea falls in? Open an issue and we'll figure it out together.

## Contributing an integration

Integration contributions should arrive as a single PR that adds one folder under integrations,
`integrations/<integration_name>/`, using the recommended structure below. Only
`README.md` is required; every other folder is optional, so include only the
parts your integration actually touches.

```
integrations/<Integration_name>/
├── README.md
├── Agent_Runtime_Tool/        
│   ├── examples/
│   │   ├── example_1.md|json  
│   │   ├── example_2.md|json  
│   │   └── example_3.md|json  
│   ├── spec.md                
│   └── mapping.md             
├── Evidence_Predicate/        
│   ├── examples/ 
│   │   ├── example_1.md|json  
│   │   ├── example_2.md|json  
│   │   └── example_3.md|json 
│   ├── spec.md                
│   └── mapping.md             
└── Gate/                      
    ├── examples/
    │   ├── example_1.md|json  
    │   ├── example_2.md|json  
    │   └── example_3.md|json     
    ├── spec.md                
    └── mapping.md             
```

### README.md

The integration README should cover:

- **Links to the project**: where the integrated tool or project lives.
- **What it is good for**
  - Problem statement
  - Usage flows
  - Relevant regulations
- **How to integrate**
  - Prerequisites
  - Touched elements (runtime / logs / evidence / gates)
  - Technical integration: the points of integration
  - Recommended lifecycle
- **Integration contents**: what is where in this folder.

### Optional component folders

Each component folder (`Agent_Runtime_Tool`, `Evidence_Predicate`, `Gate`) follows
the same layout:

- `examples/`: up to a few illustrative examples (`.md` or `.json`).
- `spec.md`: the specification of the component.
- `mapping.md`: how the component maps to the standard.

## License

By contributing, you agree your contributions are licensed under the
[Apache License 2.0](LICENSE).
