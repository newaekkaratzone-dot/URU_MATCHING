import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'uru_matching.settings')
django.setup()

from assessment.models import Trait, Major, MajorRequirement

def run_seed():
    print("กำลังสร้างกลุ่มบุคลิกภาพ (RIASEC)...")
    
    # 1. ข้อมูลกลุ่มบุคลิกภาพทั้ง 6 ด้าน พร้อมคำอธิบาย
    traits_data = {
        'R': ('นักปฏิบัติ (Realistic)', 'ชอบลงมือทำ ซ่อมแซม จัดการเครื่องจักร หรือทำงานกลางแจ้ง สนใจสิ่งที่เป็นรูปธรรม'),
        'I': ('นักวิเคราะห์ (Investigative)', 'ชอบคิดวิเคราะห์ คำนวณ ทดลองวิทยาศาสตร์ และแก้ปัญหาซับซ้อนด้วยเหตุผล'),
        'A': ('ศิลปิน (Artistic)', 'รักอิสระ มีความคิดสร้างสรรค์ ชอบศิลปะ ดนตรี การออกแบบ และการสื่อสารผ่านผลงาน'),
        'S': ('ผู้ช่วยเหลือ (Social)', 'มีจิตบริการ ชอบช่วยเหลือผู้อื่น ชอบสอนหนังสือ ดูแลสุขภาพ และทำงานกับผู้คน'),
        'E': ('ผู้นำ (Enterprising)', 'มีความเป็นผู้นำ กล้าตัดสินใจ ชอบเจรจาต่อรอง สนใจธุรกิจและการบริหารจัดการ'),
        'C': ('ผู้จัดระบบ (Conventional)', 'เจ้าระเบียบ ละเอียดรอบคอบ ชอบจัดการข้อมูล ทำงานเอกสาร บัญชี และตัวเลข')
    }

    trait_objs = {}
    for code, (name, desc) in traits_data.items():
        obj, _ = Trait.objects.update_or_create(
            code=code, 
            defaults={'name': name, 'description': desc}
        )
        trait_objs[code] = obj

    print("กำลังคำนวณและแจกจ่ายค่าน้ำหนัก (Weights) ให้ทุกสาขาวิชา...")
    
    # เคลียร์ข้อมูลเก่าทิ้งก่อนเพื่อป้องกันการซ้ำซ้อน
    MajorRequirement.objects.all().delete()
    
    majors = Major.objects.all()
    count = 0

    for major in majors:
        name = major.name
        fac = major.faculty.name
        
        # 2. อัลกอริทึมวิเคราะห์ค่าน้ำหนักจาก "คีย์เวิร์ด" (รวมกันให้ได้ 100%)
        weights = {}

        # --- สายเทคโนโลยีและคอมพิวเตอร์ ---
        if any(k in name for k in ['คอมพิวเตอร์', 'สารสนเทศ', 'ข้อมูล']):
            weights = {'I': 50, 'C': 30, 'R': 20}
        
        # --- สายวิศวกรรมและอุตสาหกรรม ---
        elif any(k in name for k in ['วิศวกรรม', 'อุตสาหการ', 'ไฟฟ้า', 'พลังงาน']):
            weights = {'R': 50, 'I': 40, 'C': 10}
            
        # --- สายวิทยาศาสตร์พื้นฐาน ---
        elif any(k in name for k in ['เคมี', 'ชีววิทยา', 'ฟิสิกส์', 'คณิตศาสตร์', 'วิทยาศาสตร์']):
            weights = {'I': 60, 'R': 20, 'C': 20}
            
        # --- สายสุขภาพและพยาบาล ---
        elif any(k in name for k in ['พยาบาล', 'สาธารณสุข', 'กีฬา', 'อาหารและโภชนากร']):
            weights = {'S': 50, 'I': 30, 'R': 20}
            
        # --- สายครุศาสตร์และการสอน ---
        elif fac == 'คณะครุศาสตร์' or any(k in name for k in ['การศึกษา', 'ประถมศึกษา', 'ปฐมวัย']):
            weights = {'S': 60, 'A': 20, 'C': 20}
            
        # --- สายบริหารธุรกิจและเศรษฐศาสตร์ ---
        elif any(k in name for k in ['บริหาร', 'จัดการ', 'ธุรกิจ', 'การตลาด', 'โลจิสติกส์', 'เศรษฐศาสตร์']):
            weights = {'E': 50, 'C': 30, 'S': 20}
            
        # --- สายบัญชี ---
        elif 'บัญชี' in name:
            weights = {'C': 60, 'I': 20, 'E': 20}
            
        # --- สายศิลปะ ภาษา และการสื่อสาร ---
        elif any(k in name for k in ['ศิลป์', 'ดนตรี', 'นาฏศิลป์', 'นิเทศ', 'ภาษา']):
            weights = {'A': 60, 'S': 20, 'E': 20}
            
        # --- สายกฎหมายและรัฐศาสตร์ ---
        elif any(k in name for k in ['นิติศาสตร์', 'รัฐประศาสนศาสตร์']):
            weights = {'E': 40, 'I': 30, 'S': 30}
            
        # --- สายเกษตร ---
        elif 'เกษตร' in name:
            weights = {'R': 50, 'I': 30, 'E': 20}
            
        # --- กรณีค้นหาไม่เจอ (ค่าเริ่มต้นแบบกลางๆ) ---
        else:
            weights = {'S': 40, 'E': 30, 'I': 30}

        # 3. นำค่าน้ำหนักที่คำนวณได้ บันทึกลงตาราง MajorRequirement
        for t_code, w_val in weights.items():
            MajorRequirement.objects.create(
                major=major,
                trait=trait_objs[t_code],
                weight=w_val
            )
        count += 1

    print(f"✨ เรียบร้อย! สร้างเกณฑ์การจับคู่ให้กับ {count} สาขาวิชาสำเร็จแล้ว")
    print("ระบบพร้อมสำหรับการคำนวณเปอร์เซ็นต์แบบสมบูรณ์!")

if __name__ == '__main__':
    run_seed()