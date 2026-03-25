from django.db import models
from django.contrib.auth.models import User

# 1. ตารางเก็บข้อมูลคณะ
class Faculty(models.Model):
    name = models.CharField(max_length=255, verbose_name="ชื่อคณะ")
    description = models.TextField(blank=True, verbose_name="รายละเอียดคณะ")
    website_url = models.URLField(blank=True, verbose_name="เว็บไซต์คณะ")
    
    class Meta:
        verbose_name = "คณะ"
        verbose_name_plural = "1. ข้อมูลคณะทั้งหมด"

    def __str__(self):
        return self.name

# 2. ตารางเก็บข้อมูลสาขาวิชา
class Major(models.Model):
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='majors', verbose_name="คณะ")
    name = models.CharField(max_length=255, verbose_name="ชื่อสาขาวิชา")
    degree = models.CharField(max_length=100, verbose_name="วุฒิการศึกษา")
    career_opportunities = models.TextField(blank=True, verbose_name="อาชีพหลังสำเร็จการศึกษา")
    
    class Meta:
        verbose_name = "สาขาวิชา"
        verbose_name_plural = "2. ข้อมูลสาขาวิชาทั้งหมด"

    def __str__(self):
        return f"{self.name} ({self.faculty.name})"

# 3. ตารางเก็บกลุ่มบุคลิกภาพ (RIASEC)
class Trait(models.Model):
    code = models.CharField(max_length=10, unique=True, verbose_name="รหัสกลุ่ม (เช่น R, I, A, S, E, C)")
    name = models.CharField(max_length=100, verbose_name="ชื่อกลุ่มบุคลิกภาพ")
    description = models.TextField(blank=True, verbose_name="คำอธิบาย")
    
    class Meta:
        verbose_name = "กลุ่มบุคลิกภาพ"
        verbose_name_plural = "3. กลุ่มบุคลิกภาพ (RIASEC)"

    def __str__(self):
        return f"{self.code} - {self.name}"

# 4. ตารางกำหนดค่าน้ำหนักว่าแต่ละสาขาต้องการบุคลิกภาพด้านไหนกี่เปอร์เซ็นต์
class MajorRequirement(models.Model):
    major = models.ForeignKey(Major, on_delete=models.CASCADE, related_name='requirements', verbose_name="สาขาวิชา")
    trait = models.ForeignKey(Trait, on_delete=models.CASCADE, verbose_name="กลุ่มบุคลิกภาพที่ต้องการ")
    weight = models.FloatField(verbose_name="น้ำหนักความสำคัญ (%)")
    
    class Meta:
        unique_together = ('major', 'trait') # ป้องกันการกรอกข้อมูลน้ำหนักซ้ำซ้อนในสาขาเดียวกัน
        verbose_name = "เกณฑ์การจับคู่"
        verbose_name_plural = "4. เกณฑ์น้ำหนักการจับคู่สาขา"
        
    def __str__(self):
        return f"{self.major.name} ต้องการ {self.trait.code} ({self.weight}%)"

# 5. ตารางคลังคำถามแบบทดสอบ
class Question(models.Model):
    trait = models.ForeignKey(Trait, on_delete=models.CASCADE, related_name='questions', verbose_name="กลุ่มบุคลิกภาพ")
    text = models.CharField(max_length=255, verbose_name="คำถาม")
    is_active = models.BooleanField(default=True, verbose_name="เปิดใช้งาน")
    
    class Meta:
        verbose_name = "คำถาม"
        verbose_name_plural = "5. คลังคำถามแบบทดสอบ"

    def __str__(self):
        return f"[{self.trait.code}] {self.text}"

# 6. ตารางเก็บคำตอบของนักเรียน
class StudentResponse(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='responses', verbose_name="นักเรียน")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="คำถาม")
    score = models.IntegerField(verbose_name="คะแนนที่เลือก (1-5)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="วันที่ตอบ")

    class Meta:
        verbose_name = "คำตอบ"
        verbose_name_plural = "6. ประวัติการตอบคำถามของนักเรียน"

    def __str__(self):
        return f"{self.user.username} - ตอบข้อ {self.question.id} ได้คะแนน {self.score}"

# 7. ตารางเก็บผลสรุปการประเมิน (เพื่อความรวดเร็วในการแสดง Dashboard โดยไม่ต้องคำนวณใหม่)
class AssessmentResult(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='assessment_result', verbose_name="นักเรียน")
    scores_summary = models.JSONField(verbose_name="สรุปคะแนน RIASEC (JSON)")
    top_matches = models.JSONField(verbose_name="สาขาที่แมทช์ Top 3 (JSON)")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="อัปเดตล่าสุด")

    class Meta:
        verbose_name = "ผลสรุปการประเมิน"
        verbose_name_plural = "7. ผลสรุปการประเมิน Dashboard"

    def __str__(self):
        return f"ผลการประเมินของ {self.user.username}"

# 8. ตารางเก็บประวัติการใช้งานระบบ (Audit Log)
class SystemLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='logs', verbose_name="ผู้ใช้งาน")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP Address")
    action = models.CharField(max_length=100, verbose_name="การกระทำ (Action)")
    details = models.JSONField(null=True, blank=True, verbose_name="รายละเอียดเพิ่มเติม")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="เวลาที่บันทึก")

    class Meta:
        ordering = ['-created_at'] # เรียงจากเหตุการณ์ล่าสุดขึ้นก่อนเสมอ
        verbose_name = "ประวัติการใช้งาน"
        verbose_name_plural = "8. ประวัติการใช้งานระบบ (Log)"

    def __str__(self):
        username = self.user.username if self.user else "Guest"
        return f"[{self.created_at.strftime('%Y-%m-%d %H:%M')}] {username} - {self.action}"