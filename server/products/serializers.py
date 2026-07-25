from django.db import transaction
from rest_framework import serializers
from .models import Product, Tag, PriceSnapshot
from shops.models import Shop
from logic.catalog_pricing.csv_row import InvalidPriceRow, normalize_price_row
from logic.catalog_pricing.normalization import convert_price_to_float

class CSVRowSerializer(serializers.Serializer):
    store_product_id = serializers.CharField(required=False, allow_blank=True)
    date = serializers.CharField(required=True)
    product_name = serializers.CharField(required=True, allow_blank=False)
    tags = serializers.CharField(required=False, allow_blank=True)
    unit = serializers.CharField(required=True, allow_blank=False)
    units_per_pack = serializers.CharField(required=True, allow_blank=False)
    packs_bought = serializers.CharField(required=True, allow_blank=False)
    sale_price = serializers.CharField(required=True, allow_blank=False)
    unit_price = serializers.CharField(required=True, allow_blank=False)
    store_name = serializers.CharField(required=True, allow_blank=False)
    store_location = serializers.CharField(required=False, allow_blank=True)
    currency = serializers.CharField(required=False, allow_blank=True)
    source = serializers.CharField(required=False, allow_blank=True)


    def create(self, validated_data):
        normalized = normalize_price_row(validated_data)

        with transaction.atomic():
            product, _ = Product.objects.get_or_create(name=normalized.product_name)
            tags = [Tag.objects.get_or_create(name=tag_name)[0] for tag_name in normalized.tags]
            product.tags.set(tags)
            product.save()

            shop, _ = Shop.objects.get_or_create(name=normalized.store_name, address=normalized.store_location)

            PriceSnapshot.objects.get_or_create(
                product=product,
                shop=shop,
                date=normalized.date,
                unit=normalized.unit,
                unit_price=normalized.unit_price,
                store_product_id=normalized.store_product_id,
                currency=normalized.currency,
                source=normalized.source
            )

        return product

    def validate(self, attrs):
        try:
            normalize_price_row(attrs)
        except InvalidPriceRow as e:
            raise serializers.ValidationError(str(e))
        return attrs

class ProductBaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'tags']
        read_only_fields = ['id']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['tags'] = TagSerializer(instance.tags.all(), many=True).data
        return data

class ProductListSerializer(ProductBaseSerializer):
    class Meta(ProductBaseSerializer.Meta):
        pass

class ProductDetailSerializer(ProductBaseSerializer):
    class Meta(ProductBaseSerializer.Meta):
        pass

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['price_snapshots'] = PriceSnapshotSerializer(PriceSnapshot.objects.filter(product=instance), many=True).data
        return data

class ShopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shop
        fields = ['id', 'name', 'address']
        read_only_fields = ['id']


class PriceSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceSnapshot
        fields = ['id', 'product', 'shop', 'date', 'unit', 'unit_price', 'currency', 'source']
        read_only_fields = ['id']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['unit_price'] = convert_price_to_float(data['unit_price'])
        return data


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']
        read_only_fields = ['id']
