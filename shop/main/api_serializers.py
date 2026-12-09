from rest_framework import serializers


class RandomNumberParametersSerializer(serializers.Serializer):
    minimum = serializers.IntegerField(required=False, default=0)
    maximum = serializers.IntegerField(required=False, default=100)

    def validate(self, attrs):
        if attrs["minimum"] > attrs["maximum"]:
            raise serializers.ValidationError(
                {"maximum": "Maximum must be greater than or equal to minimum."}
            )
        return attrs


class RandomNumberSetParametersSerializer(RandomNumberParametersSerializer):
    count = serializers.IntegerField(required=False, default=5, min_value=1, max_value=100)
