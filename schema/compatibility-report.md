# Generated WIT compatibility report

This file is generated from the active WIT files; it is not a second contract.

| File | Interface | Records | Variants | Enums | Resources | Functions |
|---|---|---:|---:|---:|---:|---:|
| `wit/input.wit` | `input-host` | 20 | 13 | 1 | 2 | 6 |
| `wit/input.wit` | `input-plugin` | 6 | 1 | 2 | 0 | 4 |
| `wit/broadcast.wit` | `broadcast-host` | 2 | 2 | 0 | 2 | 1 |
| `wit/broadcast.wit` | `broadcast-plugin` | 7 | 2 | 1 | 0 | 2 |
| `wit/enrichment.wit` | `enrichment-host` | 1 | 1 | 0 | 0 | 1 |
| `wit/enrichment.wit` | `enrichment-plugin` | 6 | 1 | 0 | 0 | 2 |
| `wit/collection-export.wit` | `collection-export-plugin` | 4 | 2 | 0 | 0 | 1 |
| `wit/io.wit` | `plugin-types` | 1 | 0 | 0 | 0 | 0 |
| `wit/io.wit` | `progress-host` | 1 | 0 | 0 | 0 | 1 |
| `wit/io.wit` | `logging-host` | 0 | 0 | 0 | 0 | 1 |
| `wit/io.wit` | `http-host` | 3 | 1 | 0 | 1 | 1 |
| `wit/io.wit` | `io-host` | 8 | 6 | 1 | 4 | 3 |

## Component worlds

The plugin-package schema lists canonical WIT worlds as the available component implementations:

| World | Imports | Exports |
|---|---|---|
| `input-world` | `io-host`, `input-host`, `http-host`, `progress-host`, `plugin-types`, `logging-host` | `input-plugin` |
| `broadcast-world` | `io-host`, `broadcast-host`, `http-host`, `progress-host`, `plugin-types`, `logging-host` | `broadcast-plugin` |
| `enrichment-world` | `io-host`, `enrichment-host`, `http-host`, `progress-host`, `plugin-types`, `logging-host` | `enrichment-plugin` |
| `collection-export-world` | `plugin-types`, `logging-host` | `collection-export-plugin` |

## Native mapping

The normative value and resource mapping is [RPC v1](../protocol/rpc-v1.md).
This report is generated inventory, not a second wire specification.
The generated schema has no Wasmtime or Component ABI dependency.
