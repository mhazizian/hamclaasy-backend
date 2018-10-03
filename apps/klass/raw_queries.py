def get_student_info_raw_query(klass_id):
    raw_query = '''
        SELECT
          info.student_id AS "id",
          info.first_name,
          info.last_name,
          info.gender,
          info.mother_id,
          info.father_id,
          info.image_link,
          info.invite_code,
          info.mother_mobile,
          info.father_mobile,
          COALESCE(badge.badge_count, 0) AS "badge_count"
        FROM
          (SELECT
             klass_class_student_membership.student_id,
             klass_class_student_membership.klass_id,
             klass_class_student_membership.invite_code,
             klass_class_student_membership.gender,
             klass_class_student_membership.first_name,
             klass_class_student_membership.last_name,
             klass_class_student_membership.mother_id,
             klass_class_student_membership.mother_mobile,
             klass_class_student_membership.father_id,
             klass_class_student_membership.father_mobile,
             file_file.link AS "image_link"
           FROM klass_class_student_membership
             JOIN file_file
               ON klass_class_student_membership.image_id = file_file.id
           WHERE klass_class_student_membership.klass_id = {klass_id}) AS info
          LEFT JOIN
          (SELECT
             user_id,
             count(user_id) AS "badge_count"
           FROM badge_user_badge
           WHERE klass_id = {klass_id}
           GROUP BY user_id) AS badge
            ON badge.user_id = info.student_id
        ORDER BY last_name;
    '''.format(klass_id=klass_id)

    return raw_query
