# Mermaid Diagram Test File

This file tests if Mermaid diagrams render correctly in your VS Code viewer.

## Prerequisites

Make sure you have one of these VS Code extensions installed:
- **Markdown Preview Mermaid Support** by Matt Bierner
- **Mermaid Markdown Syntax Highlighting** by Brian Maurer
- **Markdown Preview Enhanced** by Yiyi Wang

## Test 1: Simple Flow Chart

```mermaid
graph TD
    A[Start] --> B[Process]
    B --> C{Decision}
    C -->|Yes| D[Result 1]
    C -->|No| E[Result 2]
```

## Test 2: Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant System
    User->>System: Request
    System-->>User: Response
```

## Test 3: Entity Relationship

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ LINE-ITEM : contains
```

## Test 4: Pie Chart

```mermaid
pie title Storage Distribution
    "Medical Records" : 15
    "Lab Results" : 12
    "Prescriptions" : 10
    "Imaging" : 18
```

## Test 5: State Diagram

```mermaid
stateDiagram-v2
    [*] --> Active
    Active --> Inactive
    Inactive --> Active
    Active --> [*]
```

## Test 6: Timeline

```mermaid
timeline
    title Schedule Timeline
    
    section Hour
        5 min  : Task 1
        10 min : Task 2
        15 min : Task 3
```

## Test 7: Gantt Chart

```mermaid
gantt
    title Project Timeline
    dateFormat YYYY-MM-DD
    section Phase 1
    Task 1           :a1, 2024-01-01, 30d
    Task 2           :after a1, 20d
```

## Test 8: Git Graph

```mermaid
gitGraph
    commit
    branch develop
    checkout develop
    commit
    checkout main
    merge develop
```

## Troubleshooting

If diagrams don't render:

1. **Install Extension**: 
   - Open VS Code Command Palette (Cmd+Shift+P on Mac)
   - Type "Extensions: Install Extensions"
   - Search for "Mermaid" and install one of the recommended extensions

2. **Enable in Settings**:
   - Open VS Code Settings (Cmd+,)
   - Search for "mermaid"
   - Ensure "Markdown › Mermaid: Theme" is set

3. **Use Preview**:
   - Open this file
   - Press Cmd+Shift+V to open Markdown Preview
   - Or click the preview icon in the top right

4. **Alternative Viewers**:
   - GitHub renders mermaid diagrams natively
   - Use online tools like mermaid.live
   - Export to SVG/PNG using mermaid-cli

## Known Issues

Some complex diagrams might need adjustments:
- Remove HTML tags from labels (use plain text)
- Avoid special characters in node IDs
- Use quotes for labels with spaces
- Ensure proper indentation in subgraphs