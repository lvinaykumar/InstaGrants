```mermaid
flowchart TB

    subgraph Intake Layer
        A1[Business Questionnaire]
        A2[Document Uploads]
        A3[Financials & Impact Data]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1

    subgraph Business Profile Engine
        B1[Build Structured Business Profile]
        B2[Normalize Data]
        B3[Generate Business Keywords]
    end

    B1 --> B2 --> B3 --> C1

    subgraph Grant Search Layer
        C1[Search Federal Grant Portals]
        C2[Search State & Local Grant Portals]
        C3[Search Private Foundation Grants]
    end

    C1 --> D1
    C2 --> D1
    C3 --> D1

    subgraph Matching & Scoring
        D1[Aggregate Grant Dataset]
        D2[Eligibility Filter]
        D3[AI Match Scoring Engine]
        D4[Grant Priority Ranking]
    end

    D1 --> D2 --> D3 --> D4 --> E1

    subgraph Output & Writing
        E1[Generate Grant Requirement Checklist]
        E2[Prepare Draft Grant Package]
        E3[Send to Grant Writer for Finalization]
        E4[Submit Application]
    end

    E1 --> E2 --> E3 --> E4
```
