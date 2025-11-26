# InstaGrants Data Directory

This directory contains customer data, templates, and grant information.

## Structure

```
data/
├── customers/                    # Customer organizations
│   └── {customer-id}/           # Each customer has their own folder
│       ├── profile.json         # Organization profile data
│       ├── documents/           # Uploaded documents (501c3, bylaws, etc.)
│       ├── financials/          # Financial statements
│       └── projects/            # Grant projects
│           └── {project-id}/    # Each grant application
│               ├── proposal.md  # Generated proposal
│               ├── budget.xlsx  # Budget document
│               ├── checklist.md # Requirements checklist
│               └── attachments/ # Supporting documents
│
├── templates/                    # Reusable templates
│   ├── proposals/               # Proposal templates by cause
│   │   ├── youth-education/
│   │   ├── homelessness/
│   │   ├── healthcare/
│   │   ├── arts-culture/
│   │   ├── environment/
│   │   ├── veterans/
│   │   ├── animal-welfare/
│   │   └── ...
│   ├── budgets/                 # Budget templates
│   │   ├── standard-budget.xlsx
│   │   ├── federal-budget.xlsx
│   │   └── foundation-budget.xlsx
│   └── letters/                 # Letter templates
│       ├── letter-of-inquiry.md
│       ├── cover-letter.md
│       ├── thank-you-letter.md
│       └── mou-template.md
│
└── grants/                       # Grant opportunity data
    ├── federal/                 # Grants.gov, SAM.gov data
    ├── state/                   # State grant databases
    └── private/                 # Foundation/corporate grants
```

## Usage

### Adding a New Customer
1. Create folder: `data/customers/{customer-id}/`
2. Add profile.json with organization details
3. Upload documents to `documents/` folder

### Adding a New Project
1. Create folder: `data/customers/{customer-id}/projects/{project-id}/`
2. System will generate proposal and checklist

### Adding Templates
Drop template files into the appropriate `templates/` subfolder.
Templates are automatically available in the UI.
