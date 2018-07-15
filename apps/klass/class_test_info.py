class_test_info = {
    'school_name': None,
    'title': "مشاهیر (آزمایشی)",
    'grade': 'SE',
    'gender': 'B',
    'is_test_class': True,
}

class_test_image = [
    {
        "uuid": "fcdf2c4c-0cf4-462b-91ae-bd2acabcd9d4",
        "link": "https://storage.backtory.com/hamclassy/public/fcdf2c4c-0cf4-462b-91ae-bd2acabcd9d4.png"
    },
]

test_class_public_files = [
    {
        "uuid": "ea4fa0f2-8c36-4b21-8716-e49581fca04f",
        "link": "https://storage.backtory.com/hamclassy/public/ea4fa0f2-8c36-4b21-8716-e49581fca04f.jpg"
    },
]

class_test_parents = [
    {
        'username': 'testClass_parent1_1',
        'password': '12345678',
        'first_name': 'پدر پروین',
        'last_name': 'اعتصامی',
        'gender': 'M',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent1_2',
        'password': '12345678',
        'first_name': 'مادر پروین',
        'last_name': 'اعتصامی',
        'gender': 'F',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent2_1',
        'password': '12345678',
        'first_name': 'پدر محمود',
        'last_name': 'حسابی',
        'gender': 'M',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent2_2',
        'password': '12345678',
        'first_name': 'مادر محمود',
        'last_name': 'حسابی',
        'gender': 'F',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent3_1',
        'password': '12345678',
        'first_name': 'پدر محمدتقی',
        'last_name': 'بهار',
        'gender': 'M',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent3_2',
        'password': '12345678',
        'first_name': 'مادر محمدتقی',
        'last_name': 'بهار',
        'gender': 'F',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent4_1',
        'password': '12345678',
        'first_name': 'پدر کمال‌الدین',
        'last_name': 'بهزاد',
        'gender': 'M',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent4_2',
        'password': '12345678',
        'first_name': 'مادر کمال‌الدین',
        'last_name': 'بهزاد',
        'gender': 'F',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent5_1',
        'password': '12345678',
        'first_name': 'پدر مریم',
        'last_name': 'میرزاخانی',
        'gender': 'M',
        'is_parent': True,
    },
    {
        'username': 'testClass_parent5_2',
        'password': '12345678',
        'first_name': 'مادر مریم',
        'last_name': 'میرزاخانی',
        'gender': 'F',
        'is_parent': True,
    },
]

class_test_students = [
    {
        'username': 'testClass_student1',
        'password': '12345678',
        'first_name': 'پروین',
        'last_name': 'اعتصامی',
        'gender': 'F',
        'is_student': True,
        'father': 'testClass_parent1_1',
        'mother': 'testClass_parent1_2',
    },
    {
        'username': 'testClass_student2',
        'password': '12345678',
        'first_name': 'محمود',
        'last_name': 'حسابی',
        'gender': 'M',
        'is_student': True,
        'father': 'testClass_parent2_1',
        'mother': 'testClass_parent2_2',
    },
    {
        'username': 'testClass_student3',
        'password': '12345678',
        'first_name': 'محمدتقی',
        'last_name': 'بهار',
        'gender': 'M',
        'is_student': True,
        'father': 'testClass_parent3_1',
        'mother': 'testClass_parent3_2',
    },
    {
        'username': 'testClass_student4',
        'password': '12345678',
        'first_name': 'کمال‌الدین',
        'last_name': 'بهزاد',
        'gender': 'M',
        'is_student': True,
        'father': 'testClass_parent4_1',
        'mother': 'testClass_parent4_2',
    },
    {
        'username': 'testClass_student5',
        'password': '12345678',
        'first_name': 'مریم',
        'last_name': 'میرزاخانی',
        'gender': 'F',
        'is_student': True,
        'father': 'testClass_parent5_1',
        'mother': 'testClass_parent5_2',
    },
]

class_test_groups = [
    {
        'title': "هنرمندان",
        'members_username': [
            'testClass_student1', 'testClass_student3', 'testClass_student4'
        ]
    },
    {
        'title': "دانشمندان",
        'members_username': [
            'testClass_student2', 'testClass_student5'
        ]
    },
]

class_test_posts = [
    {
        'type': 'S',
        'description': '''امروز در کلاس درباره‌ ی زمین صحبت کردیم. کلی چیز یاد گرفتیم. 
کمال نقاشی ای از زمین برای کلاس کشید. پروین و محمدتقی شعری برای زمین سرودند. محمود و مریم هم اطلاعات علمی زیادی درباره ی زمین برای بچه ‌ها توضیح دادند.''',
        'files': ['ea4fa0f2-8c36-4b21-8716-e49581fca04f', ]
    },
    {
        'type': 'A',
        'description': '''دانش‌آموزان عزیز وارد لینک زیر شوید و سفری کوچک در سیاره‌ی مریخ داشته باشید. بعد از این که به مریخ سر زدید به کتاب خانه یا اینترنت مراجعه کنید و درباره‌ی مریخ اطلاعات بیشتری کسب کنید. روز سه شنبه بیشتر درباره‌ی مریخ صحبت می‌کنیم.

yon.ir/9IIdM''',
        'files': []
    },
]

class_test_messages = [
    # پدر مریم میرزاخانی
    {
        'type': 'teacher_message',
        'student_username': 'testClass_student5',
        'text': '''ولی گرامی سلام
مریم درباره‌ی نوابغ و دانشمندان اطلاعات بسیاری دارد و بنظر می‌رسد درباره‌‌ی آن‌ها مطالعه می‌کند. اگر شما موافقت کنید می‌خواهیم از او دعوت کنیم تا در جشن مدرسه خلاصه‌ای از آنچه می‌داند را برای هم‌کلاسی‌هایش توضیح دهد.''',
    },
    {
        'type': 'parent_message',
        'student_username': 'testClass_student5',
        'sender_username': 'testClass_parent5_1',
        'text': '''سلام. بله حتما. اگر کمکی از دست ما هم برمیاید اطلاع دهید.'''
    },

    # مادر محمود حسابی
    {
        'type': 'parent_message',
        'student_username': 'testClass_student2',
        'sender_username': 'testClass_parent2_2',
        'text': '''سلام خسته نباشید.
آیا امکان دارد محمود پس از پایان ساعت اصلی مدرسه در مدرسه بماند و از کتاب‌خانه و آزمایشگاه مدرسه استفاده کند؟''',
    },
    {
        'type': 'teacher_message',
        'student_username': 'testClass_student2',
        'text': '''سلام بر شما. بله تا یک ساعت بعد از ساعت اصلی می‌تواند از آزمایشگاه و کتاب‌خانه استفاده کند.'''
    },

    # پدر کمال الدین بهزاد
    {
        'type': 'teacher_message',
        'student_username': 'testClass_student4',
        'text': '''ولی گرامی سلام
نقاشی کمال توجه تمام مسئولان مدرسه را به خود جلب کرده‌است. می‌خواهیم اگر شما موافق باشید او برای دانش‌آموزان کوچک‌تر کلاس‌های فوق برنامه برگزار کند.'''
    },
    {
        'type': 'parent_message',
        'student_username': 'testClass_student4',
        'sender_username': 'testClass_parent4_1',
        'text': '''سلام خسته نباشید. بله موافق هستیم فقط این‌که بعدازظهرهای روزهای زوج مناسب‌تر است.'''
    },

    # مادر محمد تقی بهار
    {
        'type': 'parent_message',
        'student_username': 'testClass_student3',
        'sender_username': 'testClass_parent3_2',
        'text': '''سلام خسته نباشید.
ما در خانه هر چند روز یک بار دورهمی‌ای برای شعرخوانی داریم. محمد تقی از این دورهمی‌ها لذت می برد. دوست دارم برای سایر بچه‌های کلاس نیز همچین دورهمی‌هایی گذاشته شود تا در کنار هم یاد بگیرند. خود من داوطلب هستم تا جلسات را مدیریت کنم. نظر شما چیست؟'''
    },
    {
        'type': 'teacher_message',
        'student_username': 'testClass_student3',
        'text': '''سلام بر شما. خیلی خوب است. اول باید با مدیر مدرسه هماهنگ کنیم. در صورت موافقت ایشان ان‌شاءالله جلسه را تشکیل خواهیم داد.
'''
    },

    # پدر پروین اعتصامی
    {
        'type': 'teacher_message',
        'student_username': 'testClass_student1',
        'text': '''ولی گرامی سلام
به شما تبریک می‌گوییم. پروین مقام اول را در مسابقه شعرسرایی مدرسه بدست آورد. مثل همیشه از او حمایت کنیم تا در مسابقه منطقه نیز موفق شود.''',
    },
    {
        'type': 'parent_message',
        'student_username': 'testClass_student1',
        'sender_username': 'testClass_parent1_1',
        'text': '''سلام خسته نباشید. متشکریم. خیلی خبر خوبی بود.'''
    },

    # group messages
    {
        'type': 'group_message',
        'students_username': [
            'testClass_student1', 'testClass_student2',
            'testClass_student3', 'testClass_student4', 'testClass_student5',
        ],
        'text': '''والدین گرامی سلام
جشن تکالیف آزاد
برای روز پنج شنبه و جمعه شما مسئول تعیین تکالیف فرزندان خود هستید. درباره‌ی تعداد و شکل تکالیف با دانش‌آموزتان صحبت کنید. بعد از اینکه تکالیف مشخص شد در این جا به من اطلاع دهید. 
مسئول تصحیح تکالیف خود دانش‌آموزان هستند.''',
    },
]
