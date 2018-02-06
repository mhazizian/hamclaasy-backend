def get_student_info_raw_query(klass_id):
    raw_query = '''
    SELECT
      info.id,
      info.first_name,
      info.last_name,
      info.gender,
      info.image_link,
      info.parent_id,
      info.parent_first_name,
      info.parent_last_name,
      info.parent_gender,
      info.parent_image_link,
      COALESCE(badge.badge_count, 0) AS "badge_count"
    FROM
      (SELECT
         student.student_id AS "id",
         student.first_name AS "first_name",
         student.last_name  AS "last_name",
         student.gender     AS "gender",
         student.image_link AS "image_link",
         parent.id          AS "parent_id",
         parent.first_name  AS "parent_first_name",
         parent.last_name   AS "parent_last_name",
         parent.gender      AS "parent_gender",
         parent.image_link  AS "parent_image_link"
       FROM (SELECT
               user_user.id,
               user_user.first_name,
               user_user.last_name,
               user_user.gender,
               file_file.link AS "image_link"
             FROM user_user
               JOIN file_file
                 ON user_user.image_id = file_file.id) AS parent
         JOIN (SELECT
                 user_info.id,
                 user_info.first_name,
                 user_info.last_name,
                 user_info._parent_id,
                 user_info.gender,
                 user_info.image_link,
                 klass_class_student_membership.student_id,
                 klass_class_student_membership.klass_id
               FROM klass_class_student_membership
                 JOIN (SELECT
                         user_user.id,
                         user_user.first_name,
                         user_user.last_name,
                         user_user._parent_id,
                         user_user.gender,
                         file_file.link AS "image_link"
                       FROM user_user
                         JOIN file_file
                           ON user_user.image_id = file_file.id) AS user_info
                   ON klass_class_student_membership.student_id = user_info.id
               WHERE klass_class_student_membership.klass_id = {klass_id}) AS student
           ON student._parent_id = parent.id) AS info
      LEFT JOIN
      (SELECT
         user_id,
         count(user_id) AS "badge_count"
       FROM badge_user_badge
       WHERE klass_id = {klass_id}
       GROUP BY user_id) AS badge
       ON badge.user_id = info.id
    ORDER BY last_name;
    '''.format(klass_id=klass_id)

    return raw_query
