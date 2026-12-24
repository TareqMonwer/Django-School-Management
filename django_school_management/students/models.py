from model_utils.models import TimeStampedModel
from django_prometheus.models import ExportModelOperationsMixin

from django.db import (
    models, OperationalError, 
    IntegrityError, transaction
)
from django.db.models import Max
from django.db.models.functions import Cast
from django.conf import settings
from django_school_management.academics.models import (
    Department, Semester,
    AcademicSession, Batch, 
    TempSerialID
)
from django_school_management.institute.models import City
from django_school_management.teachers.models import Teacher
from .utils import model_help_texts


class StudentManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(
            is_alumni=False,
            is_dropped=False
        )


class AlumniManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(
            is_alumni=True
        )


class StudentBase(TimeStampedModel):
    TRIBAL_STATUS = (
        (1, 'Yes'),
        (0, 'No'),
    )
    CHILDREN_OF_FREEDOM_FIGHTER = (
        (1, 'Yes'),
        (0, 'No'),
    )
    name = models.CharField(model_help_texts.STUDENT_BASE_NAME, max_length=100)
    photo = models.ImageField(upload_to='students/applicant/')
    fathers_name = models.CharField(model_help_texts.STUDENT_BASE_FATHER_NAME, max_length=100)
    mothers_name = models.CharField(model_help_texts.STUDENT_BASE_MOTHER_NAME, max_length=100)
    date_of_birth = models.DateField(blank=True, null=True)
    email = models.EmailField()
    city = models.ForeignKey(
        City,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='students',
    )
    current_address = models.TextField()
    permanent_address = models.TextField()
    mobile_number = models.CharField(max_length=11)
    guardian_mobile_number = models.CharField(max_length=11)
    tribal_status = models.PositiveSmallIntegerField(
        choices=TRIBAL_STATUS, default=0
    )
    children_of_freedom_fighter = models.PositiveSmallIntegerField(
        choices=TRIBAL_STATUS, default=0
    )
    department_choice = models.ForeignKey(
        Department,
        on_delete=models.CASCADE
    )
    class Meta:
        abstract = True

    def __str__(self):
        return self.name


class CounselingComment(ExportModelOperationsMixin('counseling_comment'), TimeStampedModel):
    counselor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE, null=True
    )
    registrant_student = models.ForeignKey(
        'AdmissionStudent',
        on_delete=models.CASCADE, null=True
    )
    comment = models.CharField(max_length=150)

    def __str__(self):
        date = self.created.strftime("%d %B %Y")
        return self.comment
    
    class Meta:
        ordering = ['-created', ]


class AdmissionStudent(ExportModelOperationsMixin('admission_student'), StudentBase):
    APPLICATION_TYPE_CHOICE = (
        ('1', 'Online'),
        ('2', 'Offline')
    )
    EXAM_NAMES = (
        ('HSC', 'Higher Secondary Certificate'),
        ('SSC', 'Secondary School Certificate'),
        ('DAKHIL', 'Dakhil Exam'),
        ('VOCATIONAL', 'Vocational'),
    )
    gender = models.CharField(
        max_length=1,
        choices=(('M', 'Male'), ('F', 'Female')),
        blank=True,
        null=True,
        help_text='Gender (Male/Female).',
    )
    counseling_by = models.ForeignKey(
        Teacher, related_name='counselors',
        on_delete=models.CASCADE, null=True
    )
    counsel_comment = models.ManyToManyField(
        CounselingComment, blank=True
    )
    choosen_department = models.ForeignKey(
        Department, related_name='admission_students',
        on_delete=models.CASCADE,
        blank=True, null=True
    )
    exam_name = models.CharField(
        choices=EXAM_NAMES,
        max_length=10,
        blank=True,
        null=True,
    )
    passing_year = models.CharField(max_length=4, blank=True, null=True)
    group = models.CharField(max_length=15, blank=True, null=True)
    board = models.CharField(max_length=100, blank=True, null=True)
    ssc_roll = models.CharField(max_length=10, blank=True, null=True)
    ssc_registration = models.CharField(max_length=12, blank=True, null=True)
    gpa = models.DecimalField(
        decimal_places=2,
        max_digits=4,
        blank=True,
        null=True,
    )
    marksheet_image = models.ImageField(
        model_help_texts.ADMISSION_STUDENT_MARKSHEET_IMAGE,
        upload_to='students/applicants/marksheets/',
        blank=True, null=True
    )
    admission_policy_agreement = models.BooleanField(
        model_help_texts.ADMISSION_STUDENT_ADMISSION_POLICY_AGGREMENT_TEXT,
        default=False
    )
    admitted = models.BooleanField(default=False)
    admission_date = models.DateField(blank=True, null=True)
    paid = models.BooleanField(default=False)
    application_type = models.CharField(
        max_length=1,
        choices=APPLICATION_TYPE_CHOICE,
        default='1'
    )
    migration_status = models.CharField(
        max_length=255,
        blank=True, null=True
    )
    rejected = models.BooleanField(default=False)
    assigned_as_student = models.BooleanField(default=False)
    # School/madrasah: class applying for (1-10). JSC/JDC section shown when >= 9.
    applying_for_class = models.PositiveSmallIntegerField(
        blank=True, null=True,
        help_text='For school/madrasah: class level (1-10). JSC/JDC fields shown for 9-10.',
    )
    # Polytechnic BD: when HSC Science, can admit directly to 4th semester.
    admit_to_semester = models.PositiveSmallIntegerField(
        blank=True, null=True,
        help_text='Polytechnic: 1 or 4 (when HSC Science eligible for direct 4th sem).',
    )

    def __str__(self):
        return f"{self.name}"

    def save(self, *args, **kwargs):
        # Migration status (department change) only relevant for polytechnic counselling flow
        if self.choosen_department and self.department_choice != self.choosen_department:
            institute = getattr(self.department_choice, 'institute', None)
            if institute and institute.is_polytechnic:
                self.migration_status = (
                    f'From {self.department_choice} to {self.choosen_department}'
                )
        super().save(*args, **kwargs)


class Student(ExportModelOperationsMixin('student'), TimeStampedModel):
    admission_student = models.ForeignKey(
        AdmissionStudent,
        on_delete=models.CASCADE
    )
    roll = models.CharField(max_length=6, unique=True, blank=True, null=True)
    registration_number = models.CharField(max_length=6, unique=True, blank=True, null=True)
    temp_serial = models.CharField(max_length=50, blank=True, null=True)
    temporary_id = models.CharField(max_length=50, blank=True, null=True)
    semester = models.ForeignKey(
        Semester, on_delete=models.CASCADE)
    ac_session = models.ForeignKey(
        AcademicSession, on_delete=models.CASCADE,
        blank=True, null=True
    )
    batch = models.ForeignKey(
        Batch, on_delete=models.CASCADE,
        blank=True, null=True, related_name='students'
    )
    guardian_mobile = models.CharField(max_length=11, blank=True, null=True)
    admitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True
    )
    is_alumni = models.BooleanField(default=False)
    is_dropped = models.BooleanField(default=False)

    # Managers
    objects = StudentManager()
    alumnus = AlumniManager()

    class Meta:
        ordering = ['semester', 'roll', 'registration_number']

    def __str__(self):
        return '{} ({}) semester {} dept.'.format(
            self.admission_student.name,
            self.semester,
            self.admission_student.choosen_department
        )

    def _find_last_admitted_student_serial(self):
        # What is the last temp_id for this year, dept?
        # serial is text, where "9" sorts after "10": compare as numbers, and
        # leave out empty or non-numeric values, which can't be cast.
        last_serial = TempSerialID.objects.filter(
            department=self.admission_student.choosen_department,
            year=self.ac_session,
            serial__regex=r'^[0-9]{1,18}$',
        ).aggregate(last=Max(Cast('serial', models.BigIntegerField())))['last']
        # no temp_id object for this year and department yet: start from 0
        return last_serial or 0
    
    def get_temp_id(self):
        # Get current year (academic) last two digit
        year_digits = str(self.ac_session.year)[-2:]
        # Get batch of student's department
        batch_digits = self.batch.number
        # Get department code
        department_code = self.admission_student.choosen_department.code
        # Get admission serial of student by department
        temp_serial_key = self.temp_serial
        # return something like: 21-15-666-15
        temp_id = f'{year_digits}-{batch_digits}-' \
                    f'{department_code}-{temp_serial_key}'
        return temp_id

    def save(self, *args, **kwargs):
        # Check if chosen_dept == batch.dept is same or not.
        if self.admission_student.choosen_department != self.batch.department:
            raise OperationalError(
                f'Cannot assign {self.admission_student.choosen_department} '
                f'departments student to {self.batch.department} department.')
        elif self.admission_student.choosen_department == self.batch.department:
            # Set AdmissionStudent assigned_as_student=True
            self.admission_student.assigned_as_student = True
            self.admission_student.save()

        # Create temporary id for student id if temporary_id is not set yet.
        if not self.temp_serial or not self.temporary_id:
            last_temp_id = self._find_last_admitted_student_serial()
            current_temp_id = str(last_temp_id + 1)
            self.temp_serial = current_temp_id
            self.temporary_id = self.get_temp_id()
            super().save(*args, **kwargs)
            try:
                with transaction.atomic():  
                    temp_serial_id = TempSerialID.objects.create(
                        student=self,
                        department=self.admission_student.choosen_department,
                        year=self.ac_session,
                        serial=current_temp_id
                    )
                    temp_serial_id.save()
            except IntegrityError:
                pass
        else:
            super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """ Override delete method """
        # If student is deleted, AdmissionStudent.assigned_as_student
        # should be false.
        self.admission_student.assigned_as_student = False
        self.admission_student.save(*args, **kwargs)


class RegularStudent(ExportModelOperationsMixin('regular_student'), TimeStampedModel):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE
    )
    semester = models.ForeignKey(
        Semester, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.student.name} {self.semester}"
