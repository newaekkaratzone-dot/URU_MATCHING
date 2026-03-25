from django.shortcuts import render, redirect
from .models import Question, Major
import json
import random

def home_view(request):
    """ แสดงหน้า Landing Page """
    return render(request, 'assessment/home.html')

def quiz_view(request):
    """ แสดงหน้าแบบทดสอบ และประมวลผลคะแนนเมื่อกดส่ง """
    questions = Question.objects.filter(is_active=True).select_related('trait').order_by('id')
    
    if request.method == 'POST':
        # 1. รวบรวมคะแนนตามกลุ่ม RIASEC
        scores = {'R': 0, 'I': 0, 'A': 0, 'S': 0, 'E': 0, 'C': 0}
        
        for q in questions:
            # ดึงคำตอบจากฟอร์ม (ชื่อ input เป็น q_1, q_2...)
            ans = request.POST.get(f'q_{q.id}')
            if ans:
                scores[q.trait.code] += int(ans)
        
        # 2. จำลองการค้นหาสาขา (เดี๋ยวเราค่อยมาเขียนอัลกอริทึมจับคู่ของจริงทีหลัง)
        # ตอนนี้ขอสุ่มสาขาในฐานข้อมูลมา 3 อันดับเพื่อทดสอบ UI Dashboard ก่อน
        all_majors = list(Major.objects.select_related('faculty').all())
        random.shuffle(all_majors)
        selected_majors = all_majors[:3]
        
        top_matches = []
        percentages = [95, 88, 76] # จำลองเปอร์เซ็นต์
        
        for i, major in enumerate(selected_majors):
            top_matches.append({
                'major_name': major.name,
                'faculty_name': major.faculty.name,
                'percentage': percentages[i]
            })
            
        # 3. บันทึกผลลัพธ์ลง Session ชั่วคราว เพื่อส่งไปหน้า Result
        request.session['spider_scores'] = [scores['R'], scores['I'], scores['A'], scores['S'], scores['E'], scores['C']]
        request.session['top_matches'] = top_matches
        
        return redirect('result') # สั่งย้ายหน้าไปที่ result_view

    # ถ้าเพิ่งเปิดเข้ามาหน้าแรก (GET) ให้โชว์ฟอร์มแบบทดสอบปกติ
    return render(request, 'assessment/quiz.html', {'questions': questions})

def result_view(request):
    """ แสดงหน้า Dashboard สรุปผล """
    # ดึงข้อมูลจาก Session ที่เซฟไว้ตอนทำข้อสอบเสร็จ
    scores_list = request.session.get('spider_scores', [0, 0, 0, 0, 0, 0])
    top_matches = request.session.get('top_matches', [])
    
    context = {
        'scores_json': json.dumps(scores_list), # แปลงเป็น JSON เพื่อส่งให้ Chart.js ใน HTML
        'top_matches': top_matches
    }
    return render(request, 'assessment/result.html', context)