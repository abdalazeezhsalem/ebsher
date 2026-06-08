from django.core.management.base import BaseCommand
from core.models import Product, Review, GalleryItem, ProductCategory

class Command(BaseCommand):
    help = "Seeds the database with initial products, reviews, and gallery items"

    def handle(self, *args, **options):
        self.stdout.write("🌱 Seeding database...")

        # Clean existing data
        Product.objects.all().delete()
        Review.objects.all().delete()
        GalleryItem.objects.all().delete()

        # 1. Seed Products (2 per category = 8 total)
        # T-Shirts
        p1 = Product.objects.create(
            category=ProductCategory.TSHIRT,
            name="Classic Cotton T-Shirt",
            name_ar="تيشيرت قطني كلاسيكي",
            slug="classic-cotton-tshirt",
            base_price=89.99,
            colors=[
                {"name": "White", "hex": "#FFFFFF"},
                {"name": "Black", "hex": "#1a1a1a"},
                {"name": "Navy", "hex": "#1e3a5f"},
                {"name": "Red", "hex": "#dc2626"},
                {"name": "Gray", "hex": "#6b7280"},
                {"name": "Green", "hex": "#16a34a"}
            ],
            sizes=["S", "M", "L", "XL", "XXL"],
            description="Premium quality cotton t-shirt, perfect for custom printing. Comfortable fit with durable fabric that maintains shape after washing.",
            description_ar="تيشيرت قطني عالي الجودة، مثالي للطباعة المخصصة. مريح ومصنوع من قماش متين يحافظ على شكله بعد الغسيل.",
            image="core/products/tshirt.png",
            is_active=True
        )

        p2 = Product.objects.create(
            category=ProductCategory.TSHIRT,
            name="Premium V-Neck T-Shirt",
            name_ar="تيشيرت برقبة على شكل V",
            slug="premium-vneck-tshirt",
            base_price=99.99,
            colors=[
                {"name": "White", "hex": "#FFFFFF"},
                {"name": "Black", "hex": "#1a1a1a"},
                {"name": "Red", "hex": "#dc2626"},
                {"name": "Navy", "hex": "#1e3a5f"}
            ],
            sizes=["S", "M", "L", "XL"],
            description="Stylish V-neck t-shirt made from premium blended fabric. Ideal for personalized designs and corporate branding.",
            description_ar="تيشيرت أنيق برقبة على شكل V مصنوع من قماش مخلوط فاخر. مثالي للتصاميم الشخصية والعلامات التجارية.",
            image="core/products/tshirt.png",
            is_active=True
        )

        # Mugs
        p3 = Product.objects.create(
            category=ProductCategory.MUG,
            name="Ceramic Coffee Mug",
            name_ar="كوب قهوة سيراميك",
            slug="ceramic-coffee-mug",
            base_price=39.99,
            colors=[
                {"name": "White", "hex": "#FFFFFF"},
                {"name": "Black", "hex": "#1a1a1a"},
                {"name": "Blue", "hex": "#2563eb"},
                {"name": "Red", "hex": "#dc2626"},
                {"name": "Pink", "hex": "#ec4899"}
            ],
            sizes=["Standard", "Large"],
            description="High-quality ceramic mug with glossy finish. Dishwasher and microwave safe. Perfect for full-color sublimation printing.",
            description_ar="كوب سيراميك عالي الجودة بلمسة لامعة. آمن للاستخدام في غسالة الأطباق والميكروويف. مثالي للطباعة الحرارية بالألوان الكاملة.",
            image="core/products/mug.png",
            is_active=True
        )

        p4 = Product.objects.create(
            category=ProductCategory.MUG,
            name="Magic Color-Changing Mug",
            name_ar="كوب سحري متغير اللون",
            slug="magic-color-changing-mug",
            base_price=54.99,
            colors=[
                {"name": "Black", "hex": "#1a1a1a"}
            ],
            sizes=["Standard"],
            description="Heat-sensitive mug that reveals your custom design when filled with hot liquid. A unique and surprising gift option.",
            description_ar="كوب حساس للحرارة يكشف عن تصميمك المخصص عند ملئه بسائل ساخن. خيار هدية فريد ومفاجئ.",
            image="core/products/mug.png",
            is_active=True
        )

        # Medals
        p5 = Product.objects.create(
            category=ProductCategory.MEDAL,
            name="Gold Award Medal",
            name_ar="ميدالية ذهبية للتكريم",
            slug="gold-award-medal",
            base_price=74.99,
            colors=[
                {"name": "Gold", "hex": "#d4a017"},
                {"name": "Silver", "hex": "#c0c0c0"},
                {"name": "Bronze", "hex": "#cd7f32"}
            ],
            sizes=["Small", "Standard", "Large"],
            description="Premium zinc alloy medal with high-quality gold plating. Custom engraving available. Comes with ribbon in your choice of color.",
            description_ar="ميدالية فاخرة من سبيكة الزنك مطلية بالذهب عالي الجودة. نقش مخصص متاح. تأتي مع شريط بلونك المفضل.",
            image="core/products/medal.png",
            is_active=True
        )

        p6 = Product.objects.create(
            category=ProductCategory.MEDAL,
            name="Crystal Star Trophy Medal",
            name_ar="ميدالية كريستال نجمة",
            slug="crystal-star-trophy-medal",
            base_price=129.99,
            colors=[
                {"name": "Clear", "hex": "#e2e8f0"},
                {"name": "Blue", "hex": "#2563eb"}
            ],
            sizes=["Small", "Standard", "Large"],
            description="Elegant crystal star-shaped medal, perfect for corporate events, academic achievements, and sports tournaments.",
            description_ar="ميدالية كريستال أنيقة على شكل نجمة، مثالية للمناسبات الرسمية والإنجازات الأكاديمية والبطولات الرياضية.",
            image="core/products/medal.png",
            is_active=True
        )

        # Bags
        p7 = Product.objects.create(
            category=ProductCategory.BAG,
            name="Canvas Tote Bag",
            name_ar="حقيبة توت قماشية",
            slug="canvas-tote-bag",
            base_price=49.99,
            colors=[
                {"name": "Natural", "hex": "#f5f0e8"},
                {"name": "Black", "hex": "#1a1a1a"},
                {"name": "Navy", "hex": "#1e3a5f"},
                {"name": "Red", "hex": "#dc2626"},
                {"name": "Green", "hex": "#16a34a"}
            ],
            sizes=["Standard", "Large"],
            description="Durable canvas tote bag with reinforced handles. Large printing area for your custom designs. Eco-friendly and reusable.",
            description_ar="حقيبة توت قماشية متينة بمقابض معززة. مساحة طباعة كبيرة لتصاميمك المخصصة. صديقة للبيئة وقابلة لإعادة الاستخدام.",
            image="core/products/bag.png",
            is_active=True
        )

        p8 = Product.objects.create(
            category=ProductCategory.BAG,
            name="Drawstring Sports Bag",
            name_ar="حقيبة رياضية برباط",
            slug="drawstring-sports-bag",
            base_price=34.99,
            colors=[
                {"name": "Black", "hex": "#1a1a1a"},
                {"name": "Blue", "hex": "#2563eb"},
                {"name": "Red", "hex": "#dc2626"},
                {"name": "Green", "hex": "#16a34a"}
            ],
            sizes=["Standard"],
            description="Lightweight drawstring bag perfect for sports, gyms, and promotional events. Water-resistant fabric with custom print options.",
            description_ar="حقيبة خفيفة برباط مثالية للرياضة والنوادي والفعاليات الترويجية. قماش مقاوم للماء مع خيارات طباعة مخصصة.",
            image="core/products/bag.png",
            is_active=True
        )

        self.stdout.write(f"✅ Created 8 products")

        # 2. Seed Reviews (5 total, all approved)
        Review.objects.create(
            customer_name="أحمد العتيبي",
            rating=5,
            comment="Excellent quality t-shirts! The printing was sharp and the fabric is very comfortable. Will definitely order again.",
            comment_ar="تيشيرتات ممتازة الجودة! الطباعة كانت واضحة والقماش مريح جداً. بالتأكيد سأطلب مرة أخرى.",
            product_category=ProductCategory.TSHIRT,
            is_approved=True
        )

        Review.objects.create(
            customer_name="فاطمة الزهراني",
            rating=5,
            comment="The mugs arrived perfectly packaged. The colors are vibrant and the print hasn't faded even after many washes.",
            comment_ar="وصلت الأكواب مغلفة بشكل مثالي. الألوان زاهية والطباعة لم تبهت حتى بعد غسلات كثيرة.",
            product_category=ProductCategory.MUG,
            is_approved=True
        )

        Review.objects.create(
            customer_name="محمد القحطاني",
            rating=4,
            comment="Ordered custom medals for our company awards ceremony. They turned out beautifully. Delivery was a bit slow but the quality made up for it.",
            comment_ar="طلبت ميداليات مخصصة لحفل جوائز شركتنا. كانت النتيجة رائعة. التوصيل كان بطيء قليلاً لكن الجودة عوضت عن ذلك.",
            product_category=ProductCategory.MEDAL,
            is_approved=True
        )

        Review.objects.create(
            customer_name="نورة السبيعي",
            rating=5,
            comment="The tote bags are perfect for our event giveaways. Sturdy material and the printing quality exceeded our expectations.",
            comment_ar="حقائب التوت مثالية لهدايا فعالياتنا. المادة متينة وجودة الطباعة فاقت توقعاتنا.",
            product_category=ProductCategory.BAG,
            is_approved=True
        )

        Review.objects.create(
            customer_name="خالد الدوسري",
            rating=4,
            comment="Great selection of products and very responsive customer service. The custom design tool is easy to use.",
            comment_ar="تشكيلة رائعة من المنتجات وخدمة عملاء متجاوبة جداً. أداة التصميم المخصص سهلة الاستخدام.",
            product_category=ProductCategory.TSHIRT,
            is_approved=True
        )

        self.stdout.write(f"✅ Created 5 reviews")

        # 3. Seed Gallery Items (6 total)
        GalleryItem.objects.create(
            title="Corporate Team T-Shirts",
            title_ar="تيشيرتات فريق العمل",
            image_url="core/products/tshirt.png",
            category=ProductCategory.TSHIRT,
            description="Custom designed team t-shirts for a major Saudi tech company.",
            description_ar="تيشيرتات مصممة خصيصاً لفريق عمل شركة تقنية سعودية كبرى.",
            is_active=True
        )

        GalleryItem.objects.create(
            title="Wedding Favor Mugs",
            title_ar="أكواب هدايا الزفاف",
            image_url="core/products/mug.png",
            category=ProductCategory.MUG,
            description="Personalized mugs created as wedding favors with the couple's names and date.",
            description_ar="أكواب مخصصة كهدايا زفاف تحمل أسماء العروسين وتاريخ الزفاف.",
            is_active=True
        )

        GalleryItem.objects.create(
            title="Sports Championship Medals",
            title_ar="ميداليات البطولة الرياضية",
            image_url="core/products/medal.png",
            category=ProductCategory.MEDAL,
            description="Custom engraved medals for a regional football championship.",
            description_ar="ميداليات محفورة مخصصة لبطولة كرة قدم إقليمية.",
            is_active=True
        )

        GalleryItem.objects.create(
            title="Conference Swag Bags",
            title_ar="حقائب هدايا المؤتمر",
            image_url="core/products/bag.png",
            category=ProductCategory.BAG,
            description="Branded tote bags produced for a technology conference in Riyadh.",
            description_ar="حقائب توت تحمل العلامة التجارية لمؤتمر تقني في الرياض.",
            is_active=True
        )

        GalleryItem.objects.create(
            title="National Day Collection",
            title_ar="مجموعة اليوم الوطني",
            image_url="core/products/tshirt.png",
            category=ProductCategory.TSHIRT,
            description="Special edition t-shirts designed for Saudi National Day celebrations.",
            description_ar="تيشيرتات إصدار خاص مصممة لاحتفالات اليوم الوطني السعودي.",
            is_active=True
        )

        GalleryItem.objects.create(
            title="Academic Excellence Awards",
            title_ar="جوائز التفوق الأكاديمي",
            image_url="core/products/medal.png",
            category=ProductCategory.MEDAL,
            description="Crystal and gold medals crafted for university graduation ceremonies.",
            description_ar="ميداليات كريستال وذهب مصنوعة لحفلات تخرج الجامعات.",
            is_active=True
        )

        self.stdout.write(f"✅ Created 6 gallery items")
        self.stdout.write("🎉 Seeding complete!")
