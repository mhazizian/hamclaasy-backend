from rest_framework import serializers
from rest_framework.serializers import raise_errors_on_nested_writes
from rest_framework.utils import model_meta

from apps.file.models import File
from utils import exc
from .models import Badge, UserBadge
from apps.user.serializers import BaseUserSerializer


class BadgeSerializer(serializers.ModelSerializer):
    image_uuid = serializers.CharField(write_only=True)

    class Meta:
        model = Badge
        fields = ('id', 'title', 'klass', 'creator', 'image_link', 'image_uuid', 'feed_back')
        read_only_fields = ('id', 'creator', 'klass', 'image_link')

    def update(self, instance, validated_data):
        # TODO : refactor this func.
        raise_errors_on_nested_writes('update', self, validated_data)
        info = model_meta.get_field_info(instance)

        for attr, value in validated_data.items():
            if attr == 'image_uuid':
                if not validated_data['image_uuid']:
                    continue
                try:
                    image = File.objects.get(uuid=validated_data['image_uuid'])
                except File.DoesNotExist:
                    raise exc.FileNotFoundException
                instance.image = image
                continue

            if attr in info.relations and info.relations[attr].to_many:
                field = getattr(instance, attr)
                field.set(value)
            else:
                setattr(instance, attr, value)

        instance.save()
        return instance


class BadgeRelationForStudentSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer()
    assigner = BaseUserSerializer()

    class Meta:
        model = UserBadge
        fields = ('id', 'badge', 'group', 'assigner', 'assign_date')
        read_only_fields = ('id', 'assigner', 'klass', 'assign_date', 'group')


class BadgeIDSerializer(serializers.Serializer):
    id = serializers.IntegerField()


class BadgeRelationForGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBadge
        fields = ('id', 'badge', 'assigner', 'assign_date')
        read_only_fields = ('id', 'assigner', 'klass', 'assign_date', 'user', 'group')


class BadgeCountsForStudentSerializer(serializers.Serializer):
    badge_id = serializers.IntegerField()
    count = serializers.IntegerField()


class BadgeRelationForStudentWithBadgeInfoSerializer(BadgeRelationForStudentSerializer):
    badge = BadgeSerializer(read_only=True, many=False)

    class Meta:
        model = BadgeRelationForStudentSerializer.Meta.model
        fields = BadgeRelationForStudentSerializer.Meta.fields
        read_only_fields = BadgeRelationForStudentSerializer.Meta.read_only_fields


class UseBadgeSerializer(serializers.ModelSerializer):
    assigner = BaseUserSerializer(read_only=True)
    badge = BadgeSerializer(read_only=True)

    class Meta:
        model = UserBadge
        fields = ('id', 'badge', 'assigner', 'assign_date')


class BadgeFeedSerializer(BadgeRelationForStudentSerializer):
    badge = BadgeSerializer(read_only=True)
    assigner = BaseUserSerializer(read_only=True)

    class Meta:
        model = BadgeRelationForStudentSerializer.Meta.model
        fields = BadgeRelationForStudentSerializer.Meta.fields
        read_only_fields = BadgeRelationForStudentSerializer.Meta.read_only_fields