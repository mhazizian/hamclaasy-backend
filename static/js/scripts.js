$(".add-button").click(function() {
    var appendedClone = $(this).siblings(":last").clone(true).appendTo($(this).parent());

    appendedClone.find("input, textarea, select").each(function() {
        var lstMatch = $(this).prop("name").match(/(\D+)(\d+)/);
        var elmIndex = (parseInt(lstMatch[2]) + 1).toString();
        $(this).prop('name', lstMatch[1] + elmIndex);
        $(this).val('');
    });

});

$(".remove-button").click(function() {
	var tab = $(this).parents(':eq(2)');
	if (tab.children('.part-box').length > 1)
		$(this).parents(':eq(1)').remove();
});

function getCookie(c_name)
{
    var c_start;
    var c_end;
    if (document.cookie.length > 0) {
        c_start = document.cookie.indexOf(c_name + "=");
        if (c_start != -1) {
            c_start = c_start + c_name.length + 1;
            c_end = document.cookie.indexOf(";", c_start);
            if (c_end == -1) c_end = document.cookie.length;
            return unescape(document.cookie.substring(c_start, c_end));
        }
    }
    return "";
}

$(function () {
    $.ajaxSetup({
        headers: { "X-CSRFToken": getCookie("csrftoken") }
    });
});

function validateEmail(email) {
  var re = /^(([^<>()[\]\\.,;:\s@\"]+(\.[^<>()[\]\\.,;:\s@\"]+)*)|(\".+\"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/;
  return re.test(email);
}

function validateMobile(mobile) {
  var re = /^09\d{9}$/;
  return re.test(mobile);
}

$( "#talentForm" ).submit(function( event ) {
    event.preventDefault();

    var profileMobile = $('[name="profile-mobile"]').val();
    if (!validateMobile(profileMobile)) {
        alert('لطفاً شماره موبایل را با 09 شروع نمایید و هیچ گونه نویسه اضافی قرار ندهید')
        return
    }

    var profileEmail = $('[name="profile-email"]').val();
    if (!validateEmail(profileEmail)) {
        alert('لطفاً یک ایمیل صحیح وارد نمایید')
        return
    }

    var resumeFile = $('#resumeFile')[0].files[0];
    if (resumeFile) {
        if (resumeFile.size > 1024 * 1024 * 5) {
            alert('حجم فایل رزومه نباید بیشتر از ۵ مگابایت باشد');
            return
        } else if (resumeFile.type != "application/pdf") {
            alert('فایل رزومه فقط می‌تواند از نوع pdf باشد');
            return
        }
    }

    var recaptcha_response = grecaptcha.getResponse();
    if (recaptcha_response.length == 0) {
        alert('لطفاً برای حفظ امنیت گزینه مربوطه را انتخاب نمایید');
        return
    }

    var profileData = {};
    var skillData = [];
    var objectiveData = [];
    var educationData = [];
    var portfolioData = [];
    var formIndex = 0;

    $("#talentForm").serializeArray().forEach(function(item) {
        var lstMatch = item['name'].match(/(\D+)-(\D+)-(\d+)|(\D+)-(\D+)/);

        var formName = lstMatch[1] === undefined ? lstMatch[4] : lstMatch[1];
        var fieldName = lstMatch[2] === undefined ? lstMatch[5] : lstMatch[2];

        if (formName == 'profile')
            profileData[fieldName] = item['value'];
        else if (formName == 'skill') {
            skillData.push(item['value']);
        }
        else if (formName == 'objective') {
            formIndex = parseInt(lstMatch[3]) - 1;
            try {
                objectiveData[formIndex][fieldName] = item['value'];
            } catch (err) {
                var objectiveItem = {};
                objectiveItem[fieldName] = item['value'];
                objectiveData[formIndex] = objectiveItem;
            }
        }
        else if (formName == 'education') {
            formIndex = parseInt(lstMatch[3]) - 1;
            try {
                educationData[formIndex][fieldName] = item['value'];
            } catch (err) {
                var educationItem = {};
                educationItem[fieldName] = item['value'];
                educationData[formIndex] = educationItem;
            }
        }
        else if (formName == 'portfolio') {
            formIndex = parseInt(lstMatch[3]) - 1;
            try {
                portfolioData[formIndex][fieldName] = item['value'];
            } catch (err) {
                var portfolioItem = {};
                portfolioItem[fieldName] = item['value'];
                portfolioData[formIndex] = portfolioItem;
            }
        }
    });

    function removeEmptyItems(array) {
        array.forEach(function (item, index) {
            var itemIsEmpty = true;
            Object.keys(item).forEach(function (key) {
                if (item[key] != '')
                    itemIsEmpty = false;
            });
            if (itemIsEmpty)
                array.splice(index);
        });
    }

    removeEmptyItems(objectiveData);
    removeEmptyItems(educationData);
    removeEmptyItems(portfolioData);

    var content = {
        recaptchaResponse: recaptcha_response,
        profileForm: profileData,
        skillForm: skillData,
        objectiveForms: objectiveData,
        educationForms: educationData,
        portfolioForms: portfolioData
    };

    // console.log(content);

    if (profileData['firstname'] == '' ||
        profileData['lastname'] == '' ||
        profileData['email'] == '' ||
        profileData['mobile'] == '' ||
        profileData['city'] == '') {
        alert('لطفاً فیلدهای ستاره دار را تکمیل نمایید')
    } else {
        var formData = new FormData();
        formData.append('content', JSON.stringify(content));
        formData.append('resumeFile', resumeFile);
        $.ajax({
            method: "POST",
            url: "/talent/new",
            data: formData,
            async: false,
            cache: false,
            contentType: false,
            processData: false
        })
        .done(function() {
            alert('متشکریم. اطلاعات شما با موفقیت ذخیره شد');
            $('#talentForm').trigger("reset");
            // window.location.href = '/thanks';
            // console.log(msg);
        })
        .fail(function() {
            alert('عملیات با مشکل مواجه شد. لطفاً از صحت اطلاعات اطمینان حاصل فرمایید و مجدداً تلاش کنید');
        })
    }
});
