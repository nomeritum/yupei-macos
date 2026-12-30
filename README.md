# macOS บน Xiaomi Pad 8 (yupei) - 0.6

**ห้ามแฟลชหรือบูต** ยังไม่มีไฟล์บูตในชุดนี้ และค่าหน่วยความจำของเครื่อง 8 GB ยังเป็นค่าที่อนุมาน

เครื่องเป้าหมาย: 25097RP43G, RAM 8 GB, 128 GB, HyperOS 3.0.305.0.WPZMIXM

## ทำแล้ว
- แพ็กเกจ UEFI `yupeiPkg` ดัดแปลงจาก Meizu 22 (ชิป SM8735 เดียวกัน)
- จอ 3200x2136, framebuffer 0xFC800000
- เขตหน่วยความจำสงวนจากโปรเจกต์ Ubuntu ของ Pad 8
- ตัดไดรเวอร์ USB, ปุ่ม และ boot guard ของ Meizu ออก เพราะบางตัวสั่งไฟเลี้ยงด้วยค่าของ Meizu
- device tree คอมไพล์ผ่าน และแผนที่หน่วยความจำไม่ทับเขตสงวน (`tools/check.py`)

- บิลด์ UEFI ผ่าน (DEBUG, 3 MiB) ไม่มีไดรเวอร์ไฟเลี้ยง/USB ของผู้ผลิตรวมอยู่

## วิธีบิลด์ UEFI ซ้ำ
วางโฟลเดอร์ `UniXNU`, `uefi-sheng`, `UniXNU-SM8735-common`, `UniXNU-yupei` ไว้ข้างกัน แล้ว
1. checkout uefi-sheng ที่ commit ใน `uefi-yupei/upstream.toml` และดึง submodule รวมถึงของ `Mu_Basecore`
2. `uefi-yupei/scripts/apply-overlay.sh uefi-sheng`
3. ใน UniXNU: `./unixnu defconfig yupei_macos_defconfig -D ../UniXNU-yupei`
4. `./unixnu build firmware -D ../UniXNU-yupei --uefi ../uefi-sheng --edk2 ../uefi-sheng/Mu_Basecore`

UniXNU ที่ใช้ทดสอบ: 32f40716dffe7b051b6412dc8330e80bb00a63ca

## ยังไม่ได้ทำ
- ยังไม่มี boot image จริง (ซ้อมแพ็กด้วย payload เปล่าผ่านแล้ว) และยังไม่ได้ทดสอบอะไรบนเครื่องจริง
- ยังไม่มี USB log, UFS, ทัช, GPU, Wi-Fi, เสียง, แบตเตอรี่
- ต้องวัด /proc/iomem จริงของเครื่อง 8 GB

## ที่มา
- UEFI/SoC: github.com/MEIZU-22-SM8735-Development (ไลเซนส์ตามหัวไฟล์)
- ฮาร์ดแวร์ Pad 8: github.com/Denverzzq/xiaomi-pad8-ubuntu
- แกนระบบ: github.com/UniXNU

## คำเตือนเรื่องคอมเมนต์
โค้ดใน `uefi-yupei` ถูกเปลี่ยนชื่อจาก Meizu 22 อัตโนมัติ คอมเมนต์ที่บอกว่า "วัดบนบอร์ดนี้" จึงหมายถึง Meizu 22 ไม่ใช่ Pad 8

## บิลด์เคอร์เนลและ payload
ใช้ GitHub Actions (`.github/workflows/kernel.yml`, Xcode 26.6) ผ่านครบที่ run 52709932722
- รวม XNU กับ kext ของ macOS 27.3 (26C5035r) เป็น fileset: missing 0, stubbed 0
- ประกอบ payload 176 MiB ได้ พร้อมจอแสดง panic

ผลลัพธ์มีโค้ดของ Apple จึงไม่อัปโหลดออกจากเครื่องบิลด์ เก็บเฉพาะ log
รอบแรกเป็นข้อความบูตเท่านั้น: ไม่มี root volume และปิด UFS ใน device tree ของเคอร์เนล
`drivers/YupeiHooks` เป็นตัวแทนของฮาร์ดแวร์ที่ยังไม่มีไดรเวอร์ ต้องแทนที่ภายหลัง
สคริปต์ใน `mac/` ใช้ไม่ได้กับ macOS 27 เพราะ Xcode 27 ไม่มี ld-classic

## Boot DTB และการแพ็ก
- `.github/workflows/boot-dtb.yml` อ่าน dtbo และ vendor_boot ของ OS3.0.305.0.WPZMIXM ด้วย `tools/ota_pull.py` แล้วเทียบเขตสงวน และกันไม่ให้ overlay เดิมแก้ device tree ของเรา (145 fixups)
- ใช้ได้กับ dtbo ของรอมนี้เท่านั้น ถ้าอัปเดต HyperOS ต้องทำใหม่
- `tools/pack_boot.py` แพ็กเป็น header v2 สำหรับ `fastboot boot` เท่านั้น ผลลัพธ์มีโค้ด Apple ห้ามเผยแพร่
