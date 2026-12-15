from rest_framework import serializers


class OriginSerializer(serializers.Serializer):
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()


class CartOptimizeRequestSerializer(serializers.Serializer):
    items = serializers.ListField(child=serializers.CharField(), allow_empty=False)
    max_stops = serializers.IntegerField(min_value=1)
    max_distance_miles = serializers.FloatField(min_value=0)
    origin = OriginSerializer(required=False)


class PriceOptionSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    shop_id = serializers.IntegerField()
    unit_price = serializers.DecimalField(max_digits=10, decimal_places=4)
    unit = serializers.CharField()
    distance_miles = serializers.FloatField()


class ShopVisitSerializer(serializers.Serializer):
    shop_id = serializers.IntegerField()
    distance_miles = serializers.FloatField()
    items_purchased = PriceOptionSerializer(many=True)


class CartPlanSerializer(serializers.Serializer):
    visits = ShopVisitSerializer(many=True)
    total_cost = serializers.DecimalField(max_digits=10, decimal_places=4)
    total_distance_miles = serializers.FloatField()
    items_covered = serializers.ListField(child=serializers.CharField())
    items_missing = serializers.ListField(child=serializers.CharField())


class OptimizedCartResultSerializer(serializers.Serializer):
    plans = CartPlanSerializer(many=True)
