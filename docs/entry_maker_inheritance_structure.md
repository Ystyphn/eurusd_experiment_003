Diagram
```mermaid
classDiagram
    EntryMaker <|-- EntryMakerEx003


    class EntryMaker<<interface>>{
        + make_entry(**kwargs): List[float, float, float]*
    }
    class EntryMakerEx003{
        + make_entry(**kwargs): List[float, float, float]*
    }
```
