import os
from datetime import date
from django.conf import settings
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import AdmissionStudent, Student
from django_school_management.academics.models import (
    AcademicSession, Batch, Department, Semester, TempSerialID,
)
from django_school_management.students.tasks import send_admission_confirmation_email


class TestStudentsViews(TestCase):

    @classmethod
    def setUpTestData(cls):
        cmt = Department.objects.create(
            name='Computer',
            short_name='cmt',
            code=121,
        )
        img_path = os.path.join(
            settings.MEDIA_ROOT,
            AdmissionStudent.photo.field.upload_to,
            'test_image.png'
        )
        dept = Department.objects.get(id=1)
        student = AdmissionStudent.objects.create(
            name='TestStudent',
            photo=SimpleUploadedFile(
                name='test_image.png', 
                content=open(img_path, 'rb').read(), 
                content_type='image/jpeg'
            ),
            fathers_name='testfather',
            mothers_name='testmother',
            date_of_birth=date.today(),
            email='tareqmonwer137@gmail.com',
            city='13',
            current_address='testaddress',
            permanent_address='testparmanentaddress',
            mobile_number='12121212',
            guardian_mobile_number='2233223',
            tribal_status=0,
            children_of_freedom_fighter=0,
            department_choice=dept,
            choosen_department=dept,
            exam_name='HSC',
            passing_year='2020',
            group='general',
            board='dhaka',
            ssc_roll='12121',
            ssc_registration='121212121',
            gpa=2.00,
            admitted=True,
            paid=True
        )

    def test_admit_student_view_get(self):
        student = AdmissionStudent.objects.get(id=1)
        response = self.client.get(reverse(
            'students:admit_student', args=[student.id, ]
        ))
        self.assertTrue(response.status_code, 200)
    
    def test_admit_student_view_post(self):
        student = AdmissionStudent.objects.get(id=1)
        response = self.client.post(
            reverse('students:admit_student', args=[student.id, ])
        )
        self.assertTrue(response.status_code, 201)


class EmailTest(TestCase):
    def test_send_email(self):
        print('*' * 10, ' testing email sends ', '*' * 10)
        mail.send_mail(
            'Test subject',
            'Test message.',
            'tareqmonwer.dpi@gmail.com',
            ['tareqmonwer137@gmail.com'],
            fail_silently=False
        )
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, 'Test subject')


class TestTemporaryId(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.department = Department.objects.create(
            name='Computer', short_name='cmt', code=15
        )
        cls.session = AcademicSession.objects.create(year=2026)
        cls.semester = Semester.objects.create(number=1)
        cls.batch = Batch.objects.create(
            department=cls.department, year=cls.session, number=21
        )

    def admit(self):
        applicant = AdmissionStudent.objects.create(
            name='TestStudent',
            fathers_name='testfather',
            mothers_name='testmother',
            date_of_birth=date(2008, 1, 1),
            email='student@example.com',
            department_choice=self.department,
            choosen_department=self.department,
            admitted=True,
            paid=True,
        )
        return Student.objects.create(
            admission_student=applicant,
            semester=self.semester,
            batch=self.batch,
            ac_session=self.session,
        )

    def test_numbering_goes_past_nine(self):
        ids = [self.admit().temporary_id for _ in range(12)]
        self.assertEqual(ids, [f'26-21-15-{n}' for n in range(1, 13)])

    def test_blank_and_non_numeric_serials_are_ignored(self):
        for _ in range(3):
            self.admit()
        for serial, bad in zip(('1', '2'), ('', 'A-7')):
            TempSerialID.objects.filter(serial=serial).update(serial=bad)
        self.assertEqual(self.admit().temporary_id, '26-21-15-4')

    def test_numbering_starts_at_one_without_a_numeric_serial(self):
        self.admit()
        TempSerialID.objects.update(serial='')
        self.assertEqual(self.admit().temp_serial, '1')

    def test_each_department_and_session_is_numbered_separately(self):
        self.admit()
        self.session = AcademicSession.objects.create(year=2027)
        self.assertEqual(self.admit().temp_serial, '1')
        self.department = Department.objects.create(
            name='Civil', short_name='cvl', code=16
        )
        self.batch = Batch.objects.create(
            department=self.department, year=self.session, number=22
        )
        self.assertEqual(self.admit().temporary_id, '27-22-16-1')
