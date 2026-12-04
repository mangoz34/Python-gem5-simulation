# Legacy gem5 source snapshots

These files retain their original contents. They depend on APIs and build artifacts from the original gem5 checkout.

| Archive path | Intended path in a gem5 checkout |
| --- | --- |
| [`configs/common/`](configs/common/) | `configs/common/` |
| [`src/cpu/BaseCPU.py`](src/cpu/BaseCPU.py) | `src/cpu/BaseCPU.py` |
| [`src/mem/XBar.py`](src/mem/XBar.py) | `src/mem/XBar.py` |
| [`cache-variants/base-write-back.cc`](cache-variants/base-write-back.cc) | `src/mem/cache/base.cc`, write-back snapshot |
| [`cache-variants/base-write-through.cc`](cache-variants/base-write-through.cc) | `src/mem/cache/base.cc`, alternative snapshot |

The alternative C++ snapshot adds a `WriteClean` packet to the writeback list on a cache hit when the block is writable. That condition checks the block's permission, and it does not establish that the triggering request was a store. Treat the file as experimental source and check its behavior against the matching gem5 version before using it as a write-through implementation.
