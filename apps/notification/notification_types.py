class NotficationType(object):
    class NewMessage:
        KEY = "NewMessage"
        on_click_android = "android.new_message"
        on_click_web = "#!/conversation"

    class NewJoinClassRequest:
        KEY = "NewReq"
        on_click_android = "android.new_req"
        on_click_web = "#!/klass"
