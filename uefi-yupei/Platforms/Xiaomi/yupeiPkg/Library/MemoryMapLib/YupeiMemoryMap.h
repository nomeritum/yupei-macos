// SPDX-License-Identifier: BSD-3-Clause
#ifndef YUPEI_MEMORY_MAP_H
#define YUPEI_MEMORY_MAP_H

// SEC calls this before constructing the MMU tables and resource HOBs.
VOID YupeiPrepareMemoryMap (IN CONST VOID *Fdt);

#endif
