class AppException(Exception):
    code = 0
    message = ''
    status = 0

    def __init__(self, for_api=True, message='', status=0):
        self.for_api = for_api
        if message:
            self.message = message
        if status:
            self.status = status

    def __str__(self):
        return '{}-{}'.format(self.code, self.message)


class UsernameAlreadyTakenException(AppException):
    code = 1011
    message = 'نام کاربری پیش از این انتخاب شده است.'
    status = 409


class MobileAlreadyTakenException(AppException):
    code = 1012
    message = 'شماره موبایل پیش از این در هم‌کلاسی ثبت شده‌است.'
    status = 409


class EmailAlreadyTakenException(AppException):
    code = 1013
    message = 'ایمیل پیش از این انتخاب شده‌است.'
    status = 409


class MobileInvalidException(AppException):
    code = 1014
    message = 'شماره موبایل وارد شده معتبر نمی‌باشد.'
    status = 400


class EmailInvalidException(AppException):
    code = 1015
    message = 'ایمیل وارد شده معتبر نمی‌باشد.'
    status = 400


class SmsServerNotRespondingException(AppException):
    code = 1016
    message = 'سرویس پیامکی هم‌اکنون در دسترس نیست، لطفا پس از مدتی، مجددا تلاش کنید.'
    status = 503


class VerificationCodeTooManyException(AppException):
    code = 1017
    message = 'درخواست دریافت کد تایید بیش از حد مجاز ارسال‌شده، لطفا برای درخواست ارسال مجدد بعدا تلاش کنید.'
    status = 429


class VerificationCodeIsNotValidException(AppException):
    code = 1018
    message = "کد تایید معتبر نمی‌باشد."
    status = 404


class VerificationCodeIsExpiredException(AppException):
    code = 1019
    message = "زمان زیادی گذشته و کد تایید شما منقضی شده است، لطفا از ابتدا شروع کنید."
    status = 410


class VerificationCodeAlreadyUsedException(AppException):
    code = 1020
    message = "کد تایید پیش از این استفاده شده‌است."
    status = 410


class PasswordValidationException(AppException):
    code = 1021
    message = "رمز عبور وارد شده قابل قبول نیست."
    status = 400


class CurrentPasswordIncorrectException(AppException):
    code = 1022
    message = "رمز عبور جاری صحیح نمی‌باشد."
    status = 400


class UserShouldBeStudentException(AppException):
    code = 1023
    message = 'این بخش برای دانش آموزان قابل دسترس می‌باشد.'
    status = 403


class StudentIsNotInClassException(AppException):
    code = 1024
    message = "این بخش برای دانش آموزان عضو کلاس قابل دسترس است."
    status = 400


class UserGenderDoesNotMatchWithClassException(AppException):
    code = 1025
    message = "جنسیت دانش آموز با کلاس مطابقت ندارد."
    status = 400


class UserIsNotStudentException(AppException):
    code = 1026
    message = "کاربر به عنوان دانش آموز ثبت نشده‌است."
    status = 400


class ClassNotFoundException(AppException):
    code = 1027
    message = "کلاس مورد نظر یافت نشد."
    status = 404


class UserNotFoundException(AppException):
    code = 1028
    message = "کاربر مورد نظر یافت نشد."
    status = 404


class UpdateClassInfoDeniedPermission(AppException):
    code = 1029
    message = "با توجه به اینکه دانش آموزانی در کلاس ثبت نام نموده اند، امکان ویرایش کلاس وجود ندارد."
    status = 403


class BacktoryException(AppException):
    code = 1030
    message = "خطای سرور ذخیره‌سازی فایل ها رخ داد."
    status = 400


class NullFilesRequestException(AppException):
    code = 1031
    message = "در درخواست ارسال شده فایلی وجود ندارد."
    status = 400


class MemberNotFoundException(AppException):
    code = 1032
    message = "کاربر عضو گروه نمی‌باشد."
    status = 404


class FileNotFoundException(AppException):
    code = 1033
    message = "فایل مورد نظر یافت نشد."
    status = 404


class BadgeDoesNotMatchWithClassException(AppException):
    code = 1034
    message = "مدال برای این کلاس ثبت نشده‌است."
    status = 404


class BadgeDoesNotMatchWithGroupException(AppException):
    code = 1035
    message = "مدال برای این گروه ثبت نشده‌است."
    status = 400


class UserNotInConversationException(AppException):
    code = 1036
    message = "کاربر به این گفتگو تعلق ندارد."
    status = 403


class ConnectionErrorException(AppException):
    code = 1037
    message = "برقراری ارتباط با سرور مورد نظر امکان‌پذیر نمی‌باشد."
    status = 503


class CreateMessageNoDataException(AppException):
    code = 1038
    message = "حداقل یکی از مقادیر متن یا پرونده باید پر شوند."
    status = 400


class CreateClassNoDataException(AppException):
    code = 1039
    message = "حداقل یکی از مقادیر عنوان یا نام کلاس باید پر شوند."
    status = 400


class ParametersIsNotValidException(AppException):
    code = 1040
    message = "پارامترهای ارسال شده معتبر نمی باشند."
    status = 400


class ConversationNotFoundException(AppException):
    code = 1041
    message = "مکالمه مورد نظر یافت نشد."
    status = 404


class UpdateStudentInfoDeniedPermission(AppException):
    code = 1042
    message = "با توجه به اینکه فرزند شما در کلاس هایی عضو هست، تغییر جنسیت امکان پذیر نیست."
    status = 403


class CreatePostNoDataException(AppException):
    code = 1043
    message = "داستان و پوشه، باید حداقل یکی از عکس یا متن را دارا باشند"
    status = 400


class JoinClassTestException(AppException):
    code = 1044
    message = "امکان عضو شدن در کلاس های آزمایشی وجود ندارد."
    status = 403


class StudentAlreadyJoinedClassException(AppException):
    code = 1045
    message = "این دانش‌آموز قبلا در این کلاس عضو شده‌است."
    status = 400


class StudentAlreadyRequestedJoinClassException(AppException):
    code = 1046
    message = "درخواست عضویت شما قبلا در سیستم ثبت شده و در انتظار تایید معلم هست."
    status = 400


class NonShareableContentException(AppException):
    code = 1047
    message = "امکان تبدیل این محتوا به داستان یا پوشه وجود ندارد."
    status = 403


class MessageTooLongException(AppException):
    code = 1048
    message = "طول پیام از میزان مجاز بیشتر است."
    status = 400


class TooManyDevicesException(AppException):
    code = 1049
    message = "تعداد دستگاه های ثبت شده برای شما از مقدار مجاز بیشتر است."
    status = 403


class UpdateInProgressException(AppException):
    code = 1050
    message = "هم‌کلاسی در حال بروزرسانی میباشد، لطفا چند دقیقه دیگر مجددا تلاش کنید."
    status = 503


class StudentGenderIsRequiredForMixedClassesException(AppException):
    code = 1051
    message = "برای افزودن دانش‌آموز در کلاس های مختلط، انتخاب جنیست دانش‌آموز ضروری هست."
    status = 400


class InvalidInviteCodeException(AppException):
    code = 1052
    message = "کددعوت وارد شده جهت عضویت در کلاس معتبر نمی‌باشد."
    status = 404


class ChildAlreadyHasFatherException(AppException):
    code = 1053
    message = "فرزند مورد نظر از قبل دارای پدر هست."
    status = 400


class ChildAlreadyHasMotherException(AppException):
    code = 1054
    message = "فرزند مورد نظر از قبل دارای مادر هست."
    status = 400


class ChildNotFoundException(AppException):
    code = 1055
    message = "فرزند مورد نظر یافت نشد."
    status = 404


class InviteCodeExpiredException(AppException):
    code = 1056
    message = "این کد دعوت به کلاس، منقضی شده‌است و دیگر اعتبار ندارد."
    status = 400


class StudentAlreadyHasMotherException(AppException):
    code = 1057
    message = "این دانش‌آموز دارای مادر هست و امکان ویرایش شماره موبایل مادر وجود ندارد."
    status = 400


class StudentAlreadyHasFatherException(AppException):
    code = 1058
    message = "این دانش‌آموز دارای پدر هست و امکان ویرایش شماره موبایل پدر وجود ندارد."
    status = 400


class InvalidRecapthcaException(AppException):
    code = 1059
    message = "اطلاعات وارد شده برای recaptcha معتبر نمی‌باشد."
    status = 403


class TooManyAttemptsException(AppException):
    code = 1060
    message = "تعداد تلاش های ناموفق شما زیاد هست، لطفا بعدا مجددا تلاش کنید."
    status = 429


class TwoStudentHaveClassesInCommonException(AppException):
    code = 1061
    message = "فرزند مورد نظر شما، قبلا در این کلاس عضو شده‌است، لطفا فرزند دیگری را انتخاب کنید."
    status = 400


class InvalidClientIDException(AppException):
    code = 1062
    message = "Invalid Client ID"
    status = 403


class InvalidActivationCode(AppException):
    code = 1063
    message = "کد پیامکی وارد شده معتبر نمی‌باشد، این کد یک عدد هست که برای شماره همراه وارد شده پیامک میشود."
    status = 400


class MobileAlreadyTakenInSignupException(AppException):
    code = 1064
    message = 'شماره موبایل پیش از این در هم‌کلاسی ثبت شده‌است، درصورتی که این شماره متعلق به شماست، از قسمت ورود استفاده کنید.'
    status = 409


class ForbiddenSelfBeingCoTeacher(AppException):
    code = 1065
    message = "معلم کلاس نمی‌تواند کمک‌مربی همان کلاس باشد."
    status = 400


class UserIsNotTeacherException(AppException):
    code = 1066
    message = "کاربر به عنوان معلم ثبت نشده‌است."
    status = 400


class CoTeacherAlreadyAddedToClass(AppException):
    code = 1067
    message = "کاربر قبلا به‌عنوان کمک‌مربی به کلاس اضافه شده است."
    status = 409


class UserIsNotCoTeacherOfTheClass(AppException):
    code = 1068
    message = "مربی مورد نظر در کلاس ثبت نشده است."
    status = 403


class RecaptchaServerNotRespondingException(AppException):
    code = 1069
    message = 'سرویس بررسی صحت captcha در دسترس نیست، لطفا پس از مدتی، مجددا تلاش کنید.'
    status = 503


class TeacherAlreadyRequestedJoinSchoolException(AppException):
    code = 1070
    message = "درخواست عضویت شما قبلا در سیستم ثبت شده و در انتظار تایید مدیر هست."
    status = 400


class ClassAlreadyJoinedToSchoolException(AppException):
    code = 1071
    message = "کلاس شما قبلا به مدرسه اضافه شده است."
    status = 400


class BadgeDoesNotExistException(AppException):
    code = 1072
    message = "نشان مورد نظر وجود ندارد."
    status = 404


class TypeDoesNotMatchFile(AppException):
    code = 1073
    message = "فایل با نوع داده شده مطابقت ندارد."
    status = 404


class PostNotFoundException(AppException):
    code = 1074
    message = "داستان مورد نظر یافت نشد."
    status = 404


class CantChangeGenderExeption(AppException):
    code = 1075
    message = "همسر شما نیز جنسیت خود را در کلاسگرام به اشتباه تنظیم کرده است.لطفا با پشتیبانی نماس بگیرید."
    status = 400
