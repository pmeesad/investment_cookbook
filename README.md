# ระบบตรวจต้นฉบับและจัดชุดไฟล์ในเครื่อง

[![Toolchain](https://github.com/pmeesad/investment_cookbook/actions/workflows/ci.yml/badge.svg)](https://github.com/pmeesad/investment_cookbook/actions/workflows/ci.yml)

คลังสาธารณะนี้เก็บเฉพาะเครื่องมือ GitHub Actions ทดสอบด้วยข้อความและตัวเลขสมมติ เมื่อผ่านบน main หรือแท็ก v* จะส่งชุดเครื่องมือทาง Actions > Artifacts เป็นเวลา 14 วัน การเปิด pull request จะรันทดสอบโดยไม่ส่งไฟล์

## เตรียมครั้งแรก

ใช้ Python 3.12 และ TeX Live ที่มี XeLaTeX, fontspec, ucharclasses และแพ็กเกจ LaTeX ที่ต้นฉบับใช้ สำหรับ Ubuntu ติดตั้ง texlive-xetex texlive-latex-extra texlive-lang-other fonts-thai-tlwg และ python3-venv

เก็บโฟลเดอร์ต้นฉบับและผลลัพธ์ไว้ข้างนอกคลังนี้เสมอ ตัวอย่างต่อไปนี้รันจากโฟลเดอร์เครื่องมือ หลังจากแตก ZIP ต้นฉบับไว้ที่ ../private-book โดยมี main.tex ที่ระดับแรก

~~~sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python author.py ../private-book ../proof-001
~~~

Windows PowerShell เปิดสภาพแวดล้อมด้วย .\.venv\Scripts\Activate.ps1 เปลี่ยนชื่อปลายทางทุกครั้ง เช่น ../proof-002 เครื่องมือจะไม่ทับงานเก่า

## เมื่อเขียนบทใหม่

1. แก้ต้นฉบับส่วนตัว ปรับสารบัญและไฟล์รวม เพิ่ม chapterNN.tex เมื่อต้องการ PDF แยกบท
2. ตรวจโค้ดก่อนรัน Notebook เพราะโค้ดทำงานด้วยสิทธิ์ของผู้ใช้ ใช้เฉพาะไฟล์ที่เชื่อถือได้ โฟลเดอร์ชั่วคราวไม่ได้แยกสิทธิ์หรือปิดเครือข่าย
3. เรียก author.py อีกครั้ง ระบบตรวจ exp02/EXP02.ipynb exp04/EXP04.ipynb exp05/EXP05.ipynb exp08/EXP08.ipynb exp09/EXP09.ipynb exp10/EXP10.ipynb exp11/EXP11.ipynb และ exp12/EXP12.ipynb เทียบ CSV ข้างสมุด 8, 6, 7, 7, 9, 8, 8 และ 8 ตารางตามลำดับ ใช้ rtol 1e-9 และ atol 1e-10 เพิ่มรายการใหม่ใน CSV และปรับการทดสอบเมื่อขยายงาน
4. ระบบแตกชุด Overleaf ที่สร้างขึ้นแล้วคอมไพล์ main.tex, master.tex และ chapterNN.tex สองรอบ ตรวจอักขระขาด ข้อความล้น และการอ้างอิงที่ไม่สมบูรณ์ หากขั้นตอนใดล้มเหลวจะไม่สร้างชุดส่งมอบใหม่
5. เปิด PDF ตรวจด้วยตา ทวนแหล่งอ้างอิงและตัวเลขก่อนใช้ เก็บ PDF, overleaf.zip และ SHA256SUMS ในที่ส่วนตัว ตรวจด้วย sha256sum -c SHA256SUMS จากโฟลเดอร์ผลลัพธ์ ZIP รวมไฟล์ที่รองรับในโฟลเดอร์ต้นฉบับ รวมทั้งข้อมูลและสมุดทดลอง อย่าวางเอกสารอื่นปะปน

## ขอบเขตความเป็นส่วนตัว

เฉพาะการแก้เครื่องมือจึงต้องส่งเข้า GitHub ตรวจ git diff --cached และรัน python guard.py ก่อน push ทุกครั้ง รายชื่ออนุญาตตรวจชื่อไฟล์เท่านั้น ไม่ตรวจเนื้อหา CI ทำงานหลัง push จึงไม่อาจย้อนการเปิดเผยข้อมูลได้ ห้ามวางต้นฉบับใน commit, issue, log, artifact หรือ pull request แม้ใช้สาขาอื่นในคลังนี้

## ตรวจระบบและสร้างชุดเครื่องมือเอง

ในสำเนาที่ clone จาก GitHub ใช้คำสั่งต่อไปนี้เพื่อทดสอบและสร้าง author-tools.zip โดยไม่มีการเชื่อมต่อกับต้นฉบับ

~~~sh
python guard.py
python -m unittest -v
python guard.py --package
python -m zipfile -l author-tools.zip
~~~

หากใช้ ZIP ที่ดาวน์โหลดจาก Actions ให้แตกไฟล์จนพบ author.py แล้วทำตามขั้นตอนเตรียมครั้งแรก ไม่ต้องรัน guard.py เพราะคำสั่งนี้ใช้ดัชนีของ Git เฉพาะในโฟลเดอร์ที่ clone มาเท่านั้น
