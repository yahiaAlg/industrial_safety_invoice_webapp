"""
Django management command to populate database with realistic seed data
for Industrial Safety Institute management system

Usage: python manage.py populate_db [--clear]
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import transaction
from datetime import timedelta, date, time
from decimal import Decimal
import random

# Import all models
from apps.core.models import Currency, ActivityLog
from apps.accounts.models import UserProfile, UserRole, PasswordPolicy, LoginHistory
from apps.clients.models import (
    Client,
    ClientType,
    Participant,
    ClientContact,
    ClientInteraction,
)
from apps.resources.models import (
    Trainer,
    Engineer,
    Equipment,
    EquipmentMaintenance,
    ResourceAllocation,
)
from apps.formations.models import (
    FormationCategory,
    Formation,
    TrainingRoom,
    Session,
    Enrollment,
    SessionMaterial,
    SessionEquipment,
)
from apps.etudes.models import (
    StudyType,
    StudyProject,
    ProjectPhase,
    Deliverable,
    ProjectExpense,
    ProjectTeam,
    ProjectMilestone,
)
from apps.financial.models import (
    Quote,
    QuoteItem,
    Invoice,
    InvoiceItem,
    Payment,
    Expense,
    Receipt,
)
from apps.reporting.models import (
    ReportTemplate,
    ReportExecution,
    Dashboard,
    KPIDefinition,
    KPIValue,
)


class Command(BaseCommand):
    help = "Populate database with seed data for Industrial Safety Institute"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing data before populating",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write(self.style.WARNING("Clearing existing data..."))
            self.clear_data()

        self.stdout.write(self.style.SUCCESS("Starting database population..."))

        with transaction.atomic():
            # Create data in dependency order
            self.create_currency()
            self.create_password_policy()
            self.create_users()

            # Resources (trainers, engineers, equipment)
            self.create_trainers()
            self.create_engineers()
            self.create_equipment()
            self.create_equipment_maintenance()

            # Clients
            self.create_clients()
            self.create_participants()
            self.create_client_contacts()
            self.create_client_interactions()

            # Formations
            self.create_formation_categories()
            self.create_training_rooms()
            self.create_formations()
            self.create_sessions()
            self.create_enrollments()
            self.create_session_materials()
            self.create_session_equipment()

            # Studies/Études
            self.create_study_types()
            self.create_study_projects()
            self.create_project_phases()
            self.create_deliverables()
            self.create_project_expenses()
            self.create_project_teams()
            self.create_project_milestones()

            # Financial
            self.create_quotes()
            self.create_invoices()
            self.create_payments()
            self.create_expenses()

            # Reporting
            self.create_report_templates()
            self.create_dashboards()
            self.create_kpi_definitions()
            self.create_kpi_values()

            # Activity & Login History
            self.create_activity_logs()
            self.create_login_history()

            # Resource Allocations
            self.create_resource_allocations()

        self.stdout.write(self.style.SUCCESS("Database populated successfully!"))
        self.print_summary()

    def clear_data(self):
        """Clear existing data in reverse dependency order"""
        models_to_clear = [
            # Resource allocations
            ResourceAllocation,
            # Reporting
            KPIValue,
            KPIDefinition,
            ReportExecution,
            ReportTemplate,
            Dashboard,
            # Financial
            Receipt,
            Payment,
            Expense,
            InvoiceItem,
            Invoice,
            QuoteItem,
            Quote,
            # Studies/Études
            ProjectMilestone,
            ProjectTeam,
            ProjectExpense,
            Deliverable,
            ProjectPhase,
            StudyProject,
            StudyType,
            # Formations
            SessionEquipment,
            SessionMaterial,
            Enrollment,
            Session,
            Formation,
            TrainingRoom,
            FormationCategory,
            # Resources
            EquipmentMaintenance,
            Equipment,
            Engineer,
            Trainer,
            # Clients
            ClientInteraction,
            ClientContact,
            Participant,
            Client,
            # Accounts & Core
            LoginHistory,
            UserProfile,
            User,
            ActivityLog,
            PasswordPolicy,
            Currency,
        ]

        for model in models_to_clear:
            count = model.objects.count()
            if count > 0:
                model.objects.all().delete()
                self.stdout.write(f"  Deleted {count} {model.__name__} records")

    def create_currency(self):
        """Create Algerian Dinar currency"""
        Currency.objects.get_or_create(
            code="DZD",
            defaults={"name": "Dinar Algérien", "symbol": "DA", "is_default": True},
        )
        self.stdout.write("✓ Created currency")

    def create_password_policy(self):
        """Create password policy"""
        PasswordPolicy.objects.get_or_create(
            id=1,
            defaults={
                "min_length": 8,
                "require_uppercase": True,
                "require_lowercase": True,
                "require_digits": True,
                "require_symbols": False,
                "max_age_days": 90,
                "history_count": 5,
            },
        )
        self.stdout.write("✓ Created password policy")

    def create_users(self):
        """Create users with different roles"""
        users_data = [
            # Admins
            {
                "username": "admin",
                "email": "admin@institute-securite.dz",
                "first_name": "Karim",
                "last_name": "Boudiaf",
                "role": UserRole.ADMIN,
                "department": "Direction Générale",
                "phone": "0770123456",
                "employee_id": "EMP001",
            },
            # Formation Managers
            {
                "username": "resp_formation",
                "email": "formation@institute-securite.dz",
                "first_name": "Amina",
                "last_name": "Zenati",
                "role": UserRole.FORMATION_MANAGER,
                "department": "Formation",
                "phone": "0771234567",
                "employee_id": "EMP002",
            },
            # Studies Managers
            {
                "username": "resp_etudes",
                "email": "etudes@institute-securite.dz",
                "first_name": "Mohamed",
                "last_name": "Hadjadj",
                "role": UserRole.STUDIES_MANAGER,
                "department": "Études",
                "phone": "0772345678",
                "employee_id": "EMP003",
            },
            # Accountants
            {
                "username": "comptable",
                "email": "comptabilite@institute-securite.dz",
                "first_name": "Farida",
                "last_name": "Meziane",
                "role": UserRole.ACCOUNTANT,
                "department": "Finance",
                "phone": "0773456789",
                "employee_id": "EMP004",
            },
            # Managers
            {
                "username": "gestionnaire",
                "email": "gestion@institute-securite.dz",
                "first_name": "Nassim",
                "last_name": "Belkacem",
                "role": UserRole.MANAGER,
                "department": "Administration",
                "phone": "0774567890",
                "employee_id": "EMP005",
            },
            # Trainers (will also have Trainer profiles)
            {
                "username": "formateur1",
                "email": "f.benamara@institute-securite.dz",
                "first_name": "Farid",
                "last_name": "Benamara",
                "role": UserRole.TRAINER,
                "department": "Formation",
                "phone": "0775678901",
                "employee_id": "FORM001",
            },
            {
                "username": "formateur2",
                "email": "s.khelifi@institute-securite.dz",
                "first_name": "Samia",
                "last_name": "Khelifi",
                "role": UserRole.TRAINER,
                "department": "Formation",
                "phone": "0776789012",
                "employee_id": "FORM002",
            },
            {
                "username": "formateur3",
                "email": "y.benali@institute-securite.dz",
                "first_name": "Yacine",
                "last_name": "Benali",
                "role": UserRole.TRAINER,
                "department": "Formation",
                "phone": "0777890123",
                "employee_id": "FORM003",
            },
            # Engineers (will also have Engineer profiles)
            {
                "username": "ingenieur1",
                "email": "r.achour@institute-securite.dz",
                "first_name": "Rachid",
                "last_name": "Achour",
                "role": UserRole.ENGINEER,
                "department": "Études",
                "phone": "0778901234",
                "employee_id": "ING001",
            },
            {
                "username": "ingenieur2",
                "email": "n.belhadj@institute-securite.dz",
                "first_name": "Nadia",
                "last_name": "Belhadj",
                "role": UserRole.ENGINEER,
                "department": "Études",
                "phone": "0779012345",
                "employee_id": "ING002",
            },
            {
                "username": "ingenieur3",
                "email": "l.mansouri@institute-securite.dz",
                "first_name": "Leila",
                "last_name": "Mansouri",
                "role": UserRole.ENGINEER,
                "department": "Études",
                "phone": "0770234567",
                "employee_id": "ING003",
            },
        ]

        self.users = {}
        for user_data in users_data:
            employee_id = user_data.pop("employee_id")
            role = user_data.pop("role")
            department = user_data.pop("department")
            phone = user_data.pop("phone")

            user, created = User.objects.get_or_create(
                username=user_data["username"],
                defaults={
                    **user_data,
                    "is_staff": True,
                    "is_active": True,
                    "is_superuser": role == UserRole.ADMIN,
                },
            )

            if created:
                user.set_password("password123")
                user.save()

            # Create UserProfile
            UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    "role": role,
                    "department": department,
                    "phone": phone,
                    "employee_id": employee_id,
                    "is_active": True,
                    "login_count": random.randint(5, 50),
                },
            )

            self.users[user.username] = user

        self.stdout.write(f"✓ Created {len(users_data)} users with profiles")

    def create_trainers(self):
        """Create trainer resource profiles"""
        trainer_data = [
            {
                "username": "formateur1",
                "specializations": "Sécurité incendie, Premiers secours, ATEX",
                "certifications": "Certificat formateur SST, Habilitation ATEX",
                "experience_years": 8,
                "hourly_rate": Decimal("3500.00"),
                "daily_rate": Decimal("25000.00"),
                "is_external": False,
                "bio": "Formateur expérimenté en sécurité incendie et secourisme",
            },
            {
                "username": "formateur2",
                "specializations": "Ergonomie, Risques psychosociaux, Management sécurité",
                "certifications": "Master en ergonomie, Formateur agréé",
                "experience_years": 12,
                "hourly_rate": Decimal("4000.00"),
                "daily_rate": Decimal("28000.00"),
                "is_external": False,
                "bio": "Spécialiste en ergonomie et prévention des RPS",
            },
            {
                "username": "formateur3",
                "specializations": "Travaux en hauteur, Espaces confinés, Habilitation électrique",
                "certifications": "CQP Cordiste, Habilitation électrique HT",
                "experience_years": 10,
                "hourly_rate": Decimal("3800.00"),
                "daily_rate": Decimal("27000.00"),
                "is_external": False,
                "bio": "Expert en travaux à risques particuliers",
            },
        ]

        self.trainers = []
        for data in trainer_data:
            username = data.pop("username")
            user = self.users[username]
            profile = UserProfile.objects.get(user=user)

            trainer, _ = Trainer.objects.get_or_create(
                user=user,
                defaults={
                    **data,
                    "employee_id": profile.employee_id,
                    "mobile": profile.phone,
                    "phone": profile.phone,
                },
            )
            self.trainers.append(trainer)

        self.stdout.write(f"✓ Created {len(trainer_data)} trainer profiles")

    def create_engineers(self):
        """Create engineer resource profiles"""
        engineer_data = [
            {
                "username": "ingenieur1",
                "specializations": "Analyse de risques, HAZOP, Études de dangers",
                "certifications": "Ingénieur HSE, Certification HAZOP Leader",
                "experience_years": 15,
                "engineering_degree": "Ingénieur en Sécurité Industrielle",
                "professional_license": "LICPRO-2018-4521",
                "hourly_rate": Decimal("5000.00"),
                "daily_rate": Decimal("35000.00"),
                "is_external": False,
                "bio": "Expert en analyse de risques industriels",
            },
            {
                "username": "ingenieur2",
                "specializations": "Sécurité des procédés, Études ATEX, Calculs CFD",
                "certifications": "PhD Génie des Procédés, Expert ATEX",
                "experience_years": 12,
                "engineering_degree": "Ingénieur Génie des Procédés",
                "professional_license": "LICPRO-2019-6732",
                "hourly_rate": Decimal("4800.00"),
                "daily_rate": Decimal("33000.00"),
                "is_external": False,
                "bio": "Spécialiste en sécurité des procédés et zones ATEX",
            },
            {
                "username": "ingenieur3",
                "specializations": "Environnement, ISO 14001, Bilans carbone",
                "certifications": "Auditrice ISO 14001, Bilan Carbone",
                "experience_years": 8,
                "engineering_degree": "Ingénieure Environnement",
                "professional_license": "LICPRO-2021-8945",
                "hourly_rate": Decimal("4500.00"),
                "daily_rate": Decimal("31000.00"),
                "is_external": False,
                "bio": "Experte en management environnemental",
            },
        ]

        self.engineers = []
        for data in engineer_data:
            username = data.pop("username")
            user = self.users[username]
            profile = UserProfile.objects.get(user=user)

            engineer, _ = Engineer.objects.get_or_create(
                user=user,
                defaults={
                    **data,
                    "employee_id": profile.employee_id,
                    "mobile": profile.phone,
                    "phone": profile.phone,
                },
            )
            self.engineers.append(engineer)

        self.stdout.write(f"✓ Created {len(engineer_data)} engineer profiles")

    def create_equipment(self):
        """Create equipment resources"""
        equipment_data = [
            {
                "name": "Projecteur multimédia",
                "equipment_type": "audiovisuel",
                "serial_number": "PROJ-2023-001",
                "model": "Epson EB-2250U",
                "manufacturer": "Epson",
                "description": "Projecteur Full HD pour salles de formation",
                "specifications": "5000 lumens, WUXGA, HDMI/VGA",
                "purchase_date": date(2023, 3, 15),
                "purchase_price": Decimal("180000.00"),
                "current_value": Decimal("150000.00"),
                "status": "disponible",
                "location": "Salle A",
            },
            {
                "name": "Mannequin SST",
                "equipment_type": "formation",
                "serial_number": "MAN-2022-001",
                "model": "Laerdal Little Anne",
                "manufacturer": "Laerdal",
                "description": "Mannequin de formation secourisme",
                "specifications": "Adulte, avec retour qualité RCP",
                "purchase_date": date(2022, 9, 20),
                "purchase_price": Decimal("45000.00"),
                "current_value": Decimal("40000.00"),
                "status": "disponible",
                "location": "Salle Formation Pratique",
            },
            {
                "name": "Détecteur multigaz portable",
                "equipment_type": "mesure",
                "serial_number": "DET-2024-001",
                "model": "Dräger X-am 8000",
                "manufacturer": "Dräger",
                "description": "Détecteur 7 gaz pour espaces confinés",
                "specifications": "O2, CH4, H2S, CO, CO2, NH3, NO2",
                "purchase_date": date(2024, 1, 10),
                "purchase_price": Decimal("250000.00"),
                "current_value": Decimal("245000.00"),
                "status": "disponible",
                "location": "Local technique",
                "last_maintenance_date": date(2024, 11, 15),
                "next_maintenance_date": date(2025, 5, 15),
            },
            {
                "name": "Ordinateur portable formation",
                "equipment_type": "informatique",
                "serial_number": "PC-2023-005",
                "model": "Dell Latitude 5530",
                "manufacturer": "Dell",
                "description": "PC portable pour formateurs",
                "specifications": "i7-12700H, 16GB RAM, 512GB SSD",
                "purchase_date": date(2023, 6, 1),
                "purchase_price": Decimal("120000.00"),
                "current_value": Decimal("95000.00"),
                "status": "en_cours",
                "location": "Formateur Benamara",
            },
            {
                "name": "Extincteur formation CO2 5kg",
                "equipment_type": "securite",
                "serial_number": "EXT-CO2-008",
                "model": "5kg CO2",
                "manufacturer": "AFEX",
                "description": "Extincteur CO2 pour formation incendie",
                "specifications": "5kg, rechargeable",
                "purchase_date": date(2023, 2, 10),
                "purchase_price": Decimal("18000.00"),
                "current_value": Decimal("16000.00"),
                "status": "disponible",
                "location": "Zone feu pédagogique",
                "last_maintenance_date": date(2024, 12, 1),
                "next_maintenance_date": date(2025, 12, 1),
            },
        ]

        self.equipment = []
        for data in equipment_data:
            equipment, _ = Equipment.objects.get_or_create(
                serial_number=data["serial_number"], defaults=data
            )
            self.equipment.append(equipment)

        self.stdout.write(f"✓ Created {len(equipment_data)} equipment items")

    def create_equipment_maintenance(self):
        """Create equipment maintenance records"""
        if not self.equipment:
            return

        maintenance_records = []
        for equip in self.equipment[:3]:  # Add maintenance for first 3 items
            for i in range(2):
                maintenance_date = timezone.now().date() - timedelta(
                    days=random.randint(30, 180)
                )
                record = EquipmentMaintenance.objects.create(
                    equipment=equip,
                    maintenance_type=random.choice(
                        ["preventive", "corrective", "calibration"]
                    ),
                    maintenance_date=maintenance_date,
                    performed_by="Service maintenance interne",
                    description=f"Maintenance {['préventive', 'corrective', 'étalonnage'][i]} réalisée",
                    cost=Decimal(random.randint(2000, 15000)),
                    next_maintenance_date=maintenance_date + timedelta(days=180),
                )
                maintenance_records.append(record)

        self.stdout.write(f"✓ Created {len(maintenance_records)} maintenance records")

    def create_clients(self):
        """Create client companies and individuals"""
        clients_data = [
            # Companies
            {
                "name": "SONATRACH - Division Production",
                "client_type": ClientType.COMPANY,
                "contact_person": "M. Kamel Benmansour",
                "email": "k.benmansour@sonatrach.dz",
                "phone": "021456789",
                "mobile": "0660123456",
                "address_line1": "Avenue du 1er Novembre",
                "city": "Alger",
                "postal_code": "16000",
                "state_province": "Alger",
                "registration_number": "RC-16-98-1234567",
                "tax_id": "099916001234567",
                "industry": "Hydrocarbures",
                "employee_count": 45000,
                "payment_terms_days": 60,
                "credit_limit": Decimal("5000000.00"),
            },
            {
                "name": "SONELGAZ - Direction Régionale Sétif",
                "client_type": ClientType.COMPANY,
                "contact_person": "Mme Leila Boudjenah",
                "email": "l.boudjenah@sonelgaz.dz",
                "phone": "036777888",
                "mobile": "0770234567",
                "address_line1": "Rue de la Liberté",
                "city": "Sétif",
                "postal_code": "19000",
                "state_province": "Sétif",
                "registration_number": "RC-19-85-7654321",
                "tax_id": "099919007654321",
                "industry": "Énergie",
                "employee_count": 1200,
                "payment_terms_days": 45,
                "credit_limit": Decimal("2000000.00"),
            },
            {
                "name": "FERTIAL - Usine d'Arzew",
                "client_type": ClientType.COMPANY,
                "contact_person": "M. Samir Khellaf",
                "email": "s.khellaf@fertial.dz",
                "phone": "041332211",
                "mobile": "0661345678",
                "address_line1": "Zone Industrielle Arzew",
                "city": "Arzew",
                "postal_code": "31200",
                "state_province": "Oran",
                "registration_number": "RC-31-96-9876543",
                "tax_id": "099931009876543",
                "industry": "Chimie - Engrais",
                "employee_count": 800,
                "payment_terms_days": 30,
                "credit_limit": Decimal("1500000.00"),
            },
            {
                "name": "CEVITAL Agro-Industrie",
                "client_type": ClientType.COMPANY,
                "contact_person": "Mme Nawel Haddad",
                "email": "n.haddad@cevital.com",
                "phone": "034212345",
                "mobile": "0770456789",
                "address_line1": "Nouveau Port",
                "city": "Béjaïa",
                "postal_code": "06000",
                "state_province": "Béjaïa",
                "registration_number": "RC-06-99-1122334",
                "tax_id": "099906001122334",
                "industry": "Agroalimentaire",
                "employee_count": 15000,
                "payment_terms_days": 30,
                "credit_limit": Decimal("3000000.00"),
            },
            {
                "name": "SAIDAL Pharmaceutique",
                "client_type": ClientType.COMPANY,
                "contact_person": "Dr. Ahmed Boutarfa",
                "email": "a.boutarfa@saidal.dz",
                "phone": "023887766",
                "mobile": "0661567890",
                "address_line1": "Zone Industrielle Dar El Beida",
                "city": "Alger",
                "postal_code": "16100",
                "state_province": "Alger",
                "registration_number": "RC-16-82-5544332",
                "tax_id": "099916005544332",
                "industry": "Pharmaceutique",
                "employee_count": 5000,
                "payment_terms_days": 45,
                "credit_limit": Decimal("1000000.00"),
            },
            {
                "name": "Groupe Benamor BTP",
                "client_type": ClientType.COMPANY,
                "contact_person": "M. Farouk Benamor",
                "email": "contact@benamor-btp.dz",
                "phone": "025334455",
                "mobile": "0770678901",
                "address_line1": "Cité des Asphodèles",
                "city": "Constantine",
                "postal_code": "25000",
                "state_province": "Constantine",
                "registration_number": "RC-25-05-6677889",
                "tax_id": "099925006677889",
                "industry": "BTP",
                "employee_count": 350,
                "payment_terms_days": 30,
                "credit_limit": Decimal("800000.00"),
            },
            {
                "name": "Ministère de l'Industrie - Direction HSE",
                "client_type": ClientType.GOVERNMENT,
                "contact_person": "M. Youcef Benali",
                "email": "y.benali@industrie.gov.dz",
                "phone": "021998877",
                "mobile": "0660789012",
                "address_line1": "Immeuble Le Colisée",
                "city": "Alger",
                "postal_code": "16000",
                "state_province": "Alger",
                "industry": "Administration",
                "payment_terms_days": 90,
            },
            {
                "name": "Direction de la Protection Civile - Sétif",
                "client_type": ClientType.GOVERNMENT,
                "contact_person": "Cdt. Rachid Meziane",
                "email": "r.meziane@protectioncivile.dz",
                "phone": "036665544",
                "mobile": "0771890123",
                "address_line1": "Rue des Frères Bouaziz",
                "city": "Sétif",
                "postal_code": "19000",
                "state_province": "Sétif",
                "industry": "Sécurité Civile",
                "payment_terms_days": 60,
            },
            # Individuals
            {
                "name": "Belkacem Noureddine",
                "client_type": ClientType.INDIVIDUAL,
                "contact_person": "Belkacem Noureddine",
                "email": "n.belkacem@gmail.com",
                "mobile": "0770901234",
                "address_line1": "Cité 500 Logts",
                "city": "Sétif",
                "postal_code": "19000",
                "state_province": "Sétif",
                "payment_terms_days": 0,  # Cash for individuals
            },
            {
                "name": "Khadidja Mansouri",
                "client_type": ClientType.INDIVIDUAL,
                "contact_person": "Khadidja Mansouri",
                "email": "k.mansouri@outlook.com",
                "mobile": "0661012345",
                "address_line1": "Cité AADL",
                "city": "Constantine",
                "postal_code": "25000",
                "state_province": "Constantine",
                "payment_terms_days": 0,
            },
        ]

        self.clients = []
        for client_data in clients_data:
            client, _ = Client.objects.get_or_create(
                name=client_data["name"], defaults=client_data
            )
            self.clients.append(client)

        self.stdout.write(f"✓ Created {len(clients_data)} clients")

    def create_participants(self):
        """Create training participants"""
        algerian_first_names = [
            "Mohamed",
            "Ahmed",
            "Fatima",
            "Amina",
            "Karim",
            "Nadia",
            "Rachid",
            "Samia",
            "Yacine",
            "Leila",
            "Farid",
            "Nawel",
            "Hamid",
            "Yasmine",
            "Said",
            "Karima",
            "Omar",
            "Salima",
            "Tarek",
            "Houria",
            "Sofiane",
            "Naima",
            "Bilal",
            "Malika",
            "Amine",
            "Djamila",
            "Walid",
            "Soraya",
            "Hakim",
            "Farida",
        ]

        algerian_last_names = [
            "Benamara",
            "Khelifi",
            "Benali",
            "Achour",
            "Belhadj",
            "Meziane",
            "Boudiaf",
            "Zenati",
            "Hadjadj",
            "Mansouri",
            "Benmansour",
            "Boudjenah",
            "Khellaf",
            "Haddad",
            "Boutarfa",
            "Benamor",
            "Bouzid",
            "Chergui",
            "Djaballah",
            "Ferhat",
        ]

        cities = [
            "Alger",
            "Oran",
            "Constantine",
            "Sétif",
            "Annaba",
            "Batna",
            "Béjaïa",
            "Tlemcen",
            "Blida",
            "Biskra",
        ]

        job_titles = [
            "Responsable HSE",
            "Technicien de maintenance",
            "Superviseur production",
            "Chef d'équipe",
            "Ingénieur procédés",
            "Agent de sécurité",
            "Responsable qualité",
            "Électricien",
            "Mécanicien",
            "Opérateur de production",
            "Contremaître",
            "Pompier industriel",
        ]

        self.participants = []
        # Link some participants to company clients
        for i in range(50):
            first_name = random.choice(algerian_first_names)
            last_name = random.choice(algerian_last_names)

            # 70% linked to companies, 30% independent
            company = random.choice(self.clients[:8]) if random.random() < 0.7 else None

            participant_data = {
                "first_name": first_name,
                "last_name": last_name,
                "date_of_birth": date(
                    random.randint(1970, 2000),
                    random.randint(1, 12),
                    random.randint(1, 28),
                ),
                "gender": random.choice(["M", "F"]),
                "email": f"{first_name.lower()}.{last_name.lower()}@example.dz",
                "mobile": f"077{random.randint(1000000, 9999999)}",
                "city": random.choice(cities),
                "state_province": random.choice(cities),
                "company": company,
                "job_title": random.choice(job_titles) if company else "",
                "education_level": random.choice(
                    ["secondaire", "universitaire", "master", "doctorat"]
                ),
                "participant_id": f"P{str(i+1).zfill(6)}",
                "experience_years": random.randint(1, 20) if company else None,
            }

            participant, _ = Participant.objects.get_or_create(
                participant_id=participant_data["participant_id"],
                defaults=participant_data,
            )
            self.participants.append(participant)

        self.stdout.write(f"✓ Created {len(self.participants)} participants")

    def create_client_contacts(self):
        """Create additional contacts for clients"""
        contacts_created = 0
        for client in self.clients[:8]:  # Only companies
            # Create 1-3 additional contacts per company
            for i in range(random.randint(1, 3)):
                contact_data = {
                    "client": client,
                    "name": f"{random.choice(['Ahmed', 'Fatima', 'Karim', 'Samia'])} {random.choice(['Bouali', 'Chelgham', 'Driss', 'Hamidi'])}",
                    "position": random.choice(
                        [
                            "Responsable Formation",
                            "DRH",
                            "Responsable Achats",
                            "Chef de service",
                        ]
                    ),
                    "email": f"contact{i+1}@{client.name.lower().replace(' ', '')}.dz",
                    "mobile": f"077{random.randint(1000000, 9999999)}",
                    "is_primary": i == 0,
                    "is_billing": random.choice([True, False]),
                }
                ClientContact.objects.create(**contact_data)
                contacts_created += 1

        self.stdout.write(f"✓ Created {contacts_created} client contacts")

    def create_client_interactions(self):
        """Create client interaction history"""
        interactions_created = 0

        for client in self.clients[:8]:
            num_interactions = random.randint(2, 6)

            for _ in range(num_interactions):
                interaction_data = {
                    "client": client,
                    "interaction_type": random.choice(
                        ["email", "phone", "meeting", "quote", "follow_up"]
                    ),
                    "subject": random.choice(
                        [
                            "Demande de devis formation incendie",
                            "Suivi session SST",
                            "Proposition catalogue formations 2026",
                            "Planification session intra-entreprise",
                            "Demande d'attestations",
                            "Renouvellement convention annuelle",
                            "Audit sécurité sur site",
                            "Étude de dangers installation",
                        ]
                    ),
                    "description": "Discussion concernant les besoins en formation et études pour le personnel.",
                    "contact_person": client.contact_person,
                    "is_completed": random.choice([True, True, False]),
                }

                ClientInteraction.objects.create(**interaction_data)
                interactions_created += 1

        self.stdout.write(f"✓ Created {interactions_created} client interactions")

    def create_formation_categories(self):
        """Create formation categories"""
        categories_data = [
            {"name": "Sécurité Incendie", "color": "#dc3545"},
            {"name": "Secourisme", "color": "#28a745"},
            {"name": "Travaux en Hauteur", "color": "#fd7e14"},
            {"name": "Habilitation Électrique", "color": "#ffc107"},
            {"name": "ATEX - Atmosphères Explosives", "color": "#6610f2"},
            {"name": "Espaces Confinés", "color": "#6f42c1"},
            {"name": "Risques Chimiques", "color": "#e83e8c"},
            {"name": "Management Sécurité", "color": "#17a2b8"},
            {"name": "Ergonomie", "color": "#20c997"},
        ]

        self.categories = []
        for cat_data in categories_data:
            category, _ = FormationCategory.objects.get_or_create(
                name=cat_data["name"], defaults=cat_data
            )
            self.categories.append(category)

        self.stdout.write(f"✓ Created {len(categories_data)} formation categories")

    def create_training_rooms(self):
        """Create training rooms"""
        rooms_data = [
            {
                "name": "Salle Alpha",
                "location": "Bâtiment principal - 1er étage",
                "capacity": 20,
                "equipment": "Projecteur, Écran, Tableau blanc, Climatisation",
                "daily_rate": Decimal("15000.00"),
            },
            {
                "name": "Salle Beta",
                "location": "Bâtiment principal - 2ème étage",
                "capacity": 25,
                "equipment": "Projecteur, Écran, Sonorisation, Wi-Fi",
                "daily_rate": Decimal("18000.00"),
            },
            {
                "name": "Salle Gamma",
                "location": "Bâtiment annexe",
                "capacity": 15,
                "equipment": "Écran TV, Tableau blanc",
                "daily_rate": Decimal("12000.00"),
            },
            {
                "name": "Atelier Pratique",
                "location": "Zone technique",
                "capacity": 12,
                "equipment": "Établis, Outillage, EPI, Mannequins SST",
                "daily_rate": Decimal("20000.00"),
            },
        ]

        self.rooms = []
        for room_data in rooms_data:
            room, _ = TrainingRoom.objects.get_or_create(
                name=room_data["name"], defaults=room_data
            )
            self.rooms.append(room)

        self.stdout.write(f"✓ Created {len(rooms_data)} training rooms")

    def create_formations(self):
        """Create formations/training programs"""
        formations_data = [
            {
                "name": "Sauveteur Secouriste du Travail (SST)",
                "code": "FORM-SST-001",
                "category": self.categories[1],
                "description": "Formation initiale SST selon référentiel INRS",
                "objectives": "Former les salariés à porter secours en cas d'accident",
                "prerequisites": "Aucun",
                "target_audience": "Tout salarié",
                "duration_days": 2,
                "duration_hours": 14,
                "max_participants": 10,
                "min_participants": 4,
                "price_per_participant": Decimal("12000.00"),
                "program_outline": "1. Protéger\n2. Examiner\n3. Alerter\n4. Secourir",
                "materials_included": "Livret SST, Carte SST",
                "certification_type": "certificat",
                "certification_validity_years": 2,
            },
            {
                "name": "Équipier de Première Intervention (EPI)",
                "code": "FORM-INC-001",
                "category": self.categories[0],
                "description": "Formation à l'utilisation des extincteurs",
                "objectives": "Savoir utiliser un extincteur et intervenir sur un début d'incendie",
                "prerequisites": "Aucun",
                "target_audience": "Tout personnel",
                "duration_days": 0.5,
                "duration_hours": 3,
                "max_participants": 12,
                "min_participants": 6,
                "price_per_participant": Decimal("8000.00"),
                "program_outline": "1. Triangle du feu\n2. Classes de feu\n3. Extincteurs\n4. Pratique",
                "materials_included": "Support de formation",
                "certification_type": "attestation",
                "certification_validity_years": 1,
            },
            {
                "name": "Travaux en Hauteur - Port du Harnais",
                "code": "FORM-HAU-001",
                "category": self.categories[2],
                "description": "Formation au travail en hauteur avec EPI antichute",
                "objectives": "Travailler en sécurité en hauteur avec harnais",
                "prerequisites": "Aptitude médicale",
                "target_audience": "Personnel travaillant en hauteur",
                "duration_days": 1,
                "duration_hours": 7,
                "max_participants": 8,
                "min_participants": 4,
                "price_per_participant": Decimal("15000.00"),
                "program_outline": "1. Risques chute\n2. EPI antichute\n3. Points d'ancrage\n4. Pratique",
                "materials_included": "Guide pratique, Livret personnel",
                "certification_type": "certificat",
                "certification_validity_years": 3,
            },
            {
                "name": "Habilitation Électrique BS-BE Manœuvre",
                "code": "FORM-ELEC-001",
                "category": self.categories[3],
                "description": "Formation habilitation électrique basse tension",
                "objectives": "Obtenir l'habilitation BS et BE Manœuvre",
                "prerequisites": "Formation électricité de base",
                "target_audience": "Électriciens, techniciens de maintenance",
                "duration_days": 2,
                "duration_hours": 14,
                "max_participants": 12,
                "min_participants": 6,
                "price_per_participant": Decimal("18000.00"),
                "program_outline": "1. Risque électrique\n2. Règlementation\n3. EPI\n4. Interventions BT",
                "materials_included": "Carnet de prescriptions, Titre d'habilitation",
                "certification_type": "certificat",
                "certification_validity_years": 3,
            },
            {
                "name": "ATEX Niveau 0 - Sensibilisation",
                "code": "FORM-ATEX-001",
                "category": self.categories[4],
                "description": "Sensibilisation aux risques ATEX",
                "objectives": "Comprendre les risques d'explosion et les mesures de prévention",
                "prerequisites": "Aucun",
                "target_audience": "Personnel intervenant en zone ATEX",
                "duration_days": 1,
                "duration_hours": 7,
                "max_participants": 15,
                "min_participants": 6,
                "price_per_participant": Decimal("10000.00"),
                "program_outline": "1. ATEX\n2. Zonage\n3. Sources\n4. Prévention",
                "materials_included": "Livret ATEX",
                "certification_type": "attestation",
                "certification_validity_years": 3,
            },
        ]

        self.formations = []
        for formation_data in formations_data:
            formation, _ = Formation.objects.get_or_create(
                code=formation_data["code"], defaults=formation_data
            )
            self.formations.append(formation)

        self.stdout.write(f"✓ Created {len(formations_data)} formations")

    def create_sessions(self):
        """Create training sessions"""
        self.sessions = []
        base_date = timezone.now().date()

        for i in range(40):
            formation = random.choice(self.formations)
            start_date = base_date + timedelta(days=random.randint(-90, 180))
            trainer = random.choice(self.trainers)

            # Determine status based on date
            if start_date < base_date - timedelta(days=7):
                status = "terminee"
            elif start_date < base_date:
                status = "en_cours"
            elif start_date < base_date + timedelta(days=14):
                status = "confirmee"
            else:
                status = "planifiee"

            session_data = {
                "formation": formation,
                "reference": f"SESS-{str(i+1).zfill(6)}",
                "start_date": start_date,
                "end_date": start_date
                + timedelta(days=max(0, formation.duration_days - 1)),
                "start_time": time(8, 30),
                "end_time": time(16, 30),
                "trainer": trainer,
                "room": random.choice(self.rooms),
                "price_per_participant": formation.price_per_participant,
                "status": status,
            }

            session, _ = Session.objects.get_or_create(
                reference=session_data["reference"], defaults=session_data
            )
            self.sessions.append(session)

        self.stdout.write(f"✓ Created {len(self.sessions)} sessions")

    def create_enrollments(self):
        """Create participant enrollments"""
        enrollments_created = 0

        for session in self.sessions:
            num_participants = random.randint(
                session.formation.min_participants,
                min(session.formation.max_participants, len(self.participants)),
            )

            selected_participants = random.sample(self.participants, num_participants)

            for participant in selected_participants:
                status = "confirmee"
                if session.status == "terminee":
                    status = random.choice(
                        ["presente", "presente", "presente", "absente"]
                    )
                elif session.status == "en_cours":
                    status = "confirmee"

                enrollment_data = {
                    "session": session,
                    "participant": participant,
                    "status": status,
                    "price_paid": session.effective_price_per_participant,
                }

                if status == "presente":
                    enrollment_data["attendance_percentage"] = Decimal(
                        random.randint(85, 100)
                    )
                    enrollment_data["final_score"] = Decimal(random.randint(10, 20))

                enrollment, created = Enrollment.objects.get_or_create(
                    session=session, participant=participant, defaults=enrollment_data
                )

                if created:
                    enrollments_created += 1

        self.stdout.write(f"✓ Created {enrollments_created} enrollments")

    def create_session_materials(self):
        """Create session materials"""
        materials_created = 0

        for session in random.sample(self.sessions, min(15, len(self.sessions))):
            materials = [
                {
                    "session": session,
                    "name": "Support de formation",
                    "description": "Présentation PowerPoint du cours",
                    "is_required": True,
                },
                {
                    "session": session,
                    "name": "Livret participant",
                    "description": "Document remis aux participants",
                    "is_required": True,
                },
                {
                    "session": session,
                    "name": "Vidéos pédagogiques",
                    "url": "https://videos.formation.dz",
                    "is_required": False,
                },
            ]

            for material_data in materials:
                SessionMaterial.objects.create(**material_data)
                materials_created += 1

        self.stdout.write(f"✓ Created {materials_created} session materials")

    def create_session_equipment(self):
        """Create session equipment assignments"""
        assignments_created = 0

        for session in random.sample(self.sessions, min(20, len(self.sessions))):
            # Assign 1-3 equipment items per session
            selected_equipment = random.sample(
                self.equipment, min(random.randint(1, 3), len(self.equipment))
            )

            for equip in selected_equipment:
                SessionEquipment.objects.create(
                    session=session,
                    equipment=equip,
                    quantity=random.randint(1, 3),
                    notes=f"Équipement requis pour {session.formation.name}",
                )
                assignments_created += 1

        self.stdout.write(
            f"✓ Created {assignments_created} session equipment assignments"
        )

    def create_study_types(self):
        """Create study types"""
        study_types_data = [
            {
                "name": "Étude de Dangers (EDD)",
                "description": "Analyse des risques d'accidents majeurs",
                "typical_duration_days": 45,
                "base_price": Decimal("450000.00"),
            },
            {
                "name": "Analyse de Risques HAZOP",
                "description": "Hazard and Operability Study",
                "typical_duration_days": 20,
                "base_price": Decimal("280000.00"),
            },
            {
                "name": "Audit HSE",
                "description": "Audit des systèmes de management HSE",
                "typical_duration_days": 10,
                "base_price": Decimal("150000.00"),
            },
            {
                "name": "Étude d'Impact Environnemental",
                "description": "Évaluation des impacts sur l'environnement",
                "typical_duration_days": 60,
                "base_price": Decimal("500000.00"),
            },
            {
                "name": "Plan de Prévention",
                "description": "Plan de prévention pour coactivité",
                "typical_duration_days": 5,
                "base_price": Decimal("80000.00"),
            },
        ]

        self.study_types = []
        for data in study_types_data:
            study_type, _ = StudyType.objects.get_or_create(
                name=data["name"], defaults=data
            )
            self.study_types.append(study_type)

        self.stdout.write(f"✓ Created {len(study_types_data)} study types")

    def create_study_projects(self):
        """Create study projects"""
        base_date = timezone.now().date()

        projects_data = [
            {
                "title": "Étude de Dangers - Unité de Production Ammoniac",
                "client": self.clients[2],  # FERTIAL
                "study_type": self.study_types[0],
                "description": "EDD complète de l'unité de production d'ammoniac",
                "objectives": "Identifier et évaluer les risques d'accidents majeurs",
                "scope": "Unité de production, stockages, utilités",
                "site_location": "Arzew, Oran",
                "start_date": base_date - timedelta(days=60),
                "planned_end_date": base_date + timedelta(days=30),
                "estimated_budget": Decimal("520000.00"),
                "status": "en_cours",
                "priority": "haute",
            },
            {
                "title": "HAZOP - Installation de Traitement Gaz",
                "client": self.clients[0],  # SONATRACH
                "study_type": self.study_types[1],
                "description": "Analyse HAZOP du nouveau train de traitement gaz",
                "objectives": "Identifier les déviations et proposer des barrières",
                "scope": "Train de traitement gaz, compression, déshydratation",
                "site_location": "Hassi R'Mel",
                "start_date": base_date + timedelta(days=15),
                "planned_end_date": base_date + timedelta(days=45),
                "estimated_budget": Decimal("350000.00"),
                "status": "planifiee",
                "priority": "normale",
            },
            {
                "title": "Audit ISO 45001 - CEVITAL",
                "client": self.clients[3],  # CEVITAL
                "study_type": self.study_types[2],
                "description": "Audit de conformité ISO 45001",
                "objectives": "Évaluer la conformité et proposer des améliorations",
                "scope": "Ensemble des sites de production",
                "site_location": "Béjaïa",
                "start_date": base_date - timedelta(days=15),
                "planned_end_date": base_date + timedelta(days=10),
                "estimated_budget": Decimal("180000.00"),
                "status": "en_cours",
                "priority": "normale",
            },
            {
                "title": "Étude d'Impact - Extension Usine Pharmaceutique",
                "client": self.clients[4],  # SAIDAL
                "study_type": self.study_types[3],
                "description": "EIE pour l'extension de l'usine",
                "objectives": "Évaluer les impacts environnementaux du projet",
                "scope": "Nouvelle unité de production, stockages, rejets",
                "site_location": "Dar El Beida, Alger",
                "start_date": base_date - timedelta(days=90),
                "planned_end_date": base_date - timedelta(days=10),
                "actual_end_date": base_date - timedelta(days=5),
                "estimated_budget": Decimal("580000.00"),
                "actual_cost": Decimal("565000.00"),
                "status": "termine",
                "priority": "haute",
            },
            {
                "title": "Plan de Prévention - Arrêt Maintenance",
                "client": self.clients[1],  # SONELGAZ
                "study_type": self.study_types[4],
                "description": "Plan de prévention pour grand arrêt maintenance",
                "objectives": "Assurer la sécurité des interventions multi-entreprises",
                "scope": "Centrale thermique - arrêt programmé",
                "site_location": "Sétif",
                "start_date": base_date + timedelta(days=30),
                "planned_end_date": base_date + timedelta(days=40),
                "estimated_budget": Decimal("95000.00"),
                "status": "brouillon",
                "priority": "normale",
            },
        ]

        self.study_projects = []
        for i, data in enumerate(projects_data):
            # Assign project manager
            data["project_manager"] = self.engineers[i % len(self.engineers)]

            # Generate reference
            data["reference"] = f"ETU-{str(i+1).zfill(6)}"

            project, _ = StudyProject.objects.get_or_create(
                reference=data["reference"], defaults=data
            )
            self.study_projects.append(project)

        self.stdout.write(f"✓ Created {len(projects_data)} study projects")

    def create_project_phases(self):
        """Create project phases"""
        phases_created = 0

        for project in self.study_projects[:3]:  # Add phases to first 3 projects
            if project.study_type.name == "Étude de Dangers (EDD)":
                phases_data = [
                    {
                        "project": project,
                        "name": "Phase 1 - Collecte données",
                        "description": "Collecte des données procédé, installations, produits",
                        "order": 1,
                        "planned_start_date": project.start_date,
                        "planned_end_date": project.start_date + timedelta(days=10),
                        "estimated_hours": Decimal("80.0"),
                        "is_billable": True,
                        "invoice_amount": Decimal("100000.00"),
                        "deliverables_required": "Rapport de collecte, Plans, FDS",
                        "status": (
                            "termine" if project.status == "en_cours" else "planifiee"
                        ),
                    },
                    {
                        "project": project,
                        "name": "Phase 2 - Analyse des risques",
                        "description": "Identification et évaluation des risques",
                        "order": 2,
                        "planned_start_date": project.start_date + timedelta(days=11),
                        "planned_end_date": project.start_date + timedelta(days=35),
                        "estimated_hours": Decimal("180.0"),
                        "is_billable": True,
                        "invoice_amount": Decimal("250000.00"),
                        "deliverables_required": "Matrices de risques, Arbres d'événements",
                        "status": (
                            "en_cours" if project.status == "en_cours" else "planifiee"
                        ),
                    },
                    {
                        "project": project,
                        "name": "Phase 3 - Rédaction rapport",
                        "description": "Rédaction du rapport d'EDD",
                        "order": 3,
                        "planned_start_date": project.start_date + timedelta(days=36),
                        "planned_end_date": project.planned_end_date,
                        "estimated_hours": Decimal("120.0"),
                        "is_billable": True,
                        "invoice_amount": Decimal("170000.00"),
                        "deliverables_required": "Rapport EDD final, Résumé non technique",
                        "status": "planifiee",
                    },
                ]
            else:
                phases_data = [
                    {
                        "project": project,
                        "name": "Phase 1 - Préparation",
                        "description": "Préparation et planification de l'étude",
                        "order": 1,
                        "planned_start_date": project.start_date,
                        "planned_end_date": project.start_date + timedelta(days=5),
                        "estimated_hours": Decimal("40.0"),
                        "is_billable": True,
                        "invoice_amount": Decimal("50000.00"),
                        "deliverables_required": "Plan d'étude",
                        "status": (
                            "termine" if project.status != "brouillon" else "planifiee"
                        ),
                    },
                    {
                        "project": project,
                        "name": "Phase 2 - Réalisation",
                        "description": "Réalisation de l'étude",
                        "order": 2,
                        "planned_start_date": project.start_date + timedelta(days=6),
                        "planned_end_date": project.planned_end_date
                        - timedelta(days=7),
                        "estimated_hours": Decimal("120.0"),
                        "is_billable": True,
                        "invoice_amount": Decimal("180000.00"),
                        "deliverables_required": "Résultats d'analyse",
                        "status": (
                            "en_cours" if project.status == "en_cours" else "planifiee"
                        ),
                    },
                ]

            for phase_data in phases_data:
                phase_data["assigned_engineer"] = random.choice(self.engineers)
                phase, created = ProjectPhase.objects.get_or_create(
                    project=phase_data["project"],
                    order=phase_data["order"],
                    defaults=phase_data,
                )
                if created:
                    phases_created += 1

        self.stdout.write(f"✓ Created {phases_created} project phases")

    def create_deliverables(self):
        """Create project deliverables"""
        deliverables_created = 0

        for project in self.study_projects[:3]:
            for phase in project.phases.all():
                deliverables_data = [
                    {
                        "phase": phase,
                        "name": f"Rapport - {phase.name}",
                        "description": f"Rapport de la {phase.name}",
                        "type": "rapport",
                        "version": "1.0",
                        "due_date": phase.planned_end_date,
                        "status": (
                            "approuve" if phase.status == "termine" else "brouillon"
                        ),
                    },
                ]

                for deliv_data in deliverables_data:
                    if deliv_data["status"] == "approuve":
                        deliv_data["submitted_date"] = (
                            phase.planned_end_date - timedelta(days=2)
                        )
                        deliv_data["approved_date"] = phase.planned_end_date

                    deliverable, created = Deliverable.objects.get_or_create(
                        phase=deliv_data["phase"],
                        name=deliv_data["name"],
                        defaults=deliv_data,
                    )
                    if created:
                        deliverables_created += 1

        self.stdout.write(f"✓ Created {deliverables_created} deliverables")

    def create_project_expenses(self):
        """Create project-specific expenses"""
        expenses_created = 0

        for project in self.study_projects[:3]:
            expenses_data = [
                {
                    "project": project,
                    "description": "Déplacement sur site",
                    "category": "transport",
                    "amount": Decimal("8500.00"),
                    "expense_date": project.start_date + timedelta(days=3),
                    "is_approved": True,
                },
                {
                    "project": project,
                    "description": "Hébergement équipe",
                    "category": "hebergement",
                    "amount": Decimal("15000.00"),
                    "expense_date": project.start_date + timedelta(days=5),
                    "is_approved": True,
                },
            ]

            for expense_data in expenses_data:
                if expense_data["is_approved"]:
                    expense_data["approved_by"] = self.users["admin"]
                    expense_data["approved_date"] = expense_data[
                        "expense_date"
                    ] + timedelta(days=2)

                ProjectExpense.objects.create(**expense_data)
                expenses_created += 1

        self.stdout.write(f"✓ Created {expenses_created} project expenses")

    def create_project_teams(self):
        """Create project team assignments"""
        teams_created = 0

        for project in self.study_projects:
            # Assign 1-3 engineers per project
            num_engineers = min(random.randint(1, 3), len(self.engineers))
            selected_engineers = random.sample(self.engineers, num_engineers)

            for i, engineer in enumerate(selected_engineers):
                role = (
                    "chef_projet"
                    if i == 0
                    else random.choice(
                        ["ingenieur_senior", "ingenieur_junior", "consultant"]
                    )
                )

                ProjectTeam.objects.create(
                    project=project,
                    engineer=engineer,
                    role=role,
                    start_date=project.start_date,
                    end_date=project.planned_end_date,
                    allocation_percentage=random.randint(30, 100),
                    is_active=project.status in ["en_cours", "planifiee"],
                )
                teams_created += 1

        self.stdout.write(f"✓ Created {teams_created} project team assignments")

    def create_project_milestones(self):
        """Create project milestones"""
        milestones_created = 0

        for project in self.study_projects[:3]:
            milestones_data = [
                {
                    "project": project,
                    "name": "Kick-off meeting",
                    "description": "Réunion de lancement du projet",
                    "planned_date": project.start_date + timedelta(days=1),
                    "is_critical": True,
                    "is_completed": project.status != "brouillon",
                },
                {
                    "project": project,
                    "name": "Revue mi-parcours",
                    "description": "Revue d'avancement à mi-parcours",
                    "planned_date": project.start_date + timedelta(days=20),
                    "is_critical": False,
                    "is_completed": project.status == "termine",
                },
                {
                    "project": project,
                    "name": "Livraison finale",
                    "description": "Livraison du rapport final",
                    "planned_date": project.planned_end_date,
                    "is_critical": True,
                    "is_completed": project.status == "termine",
                },
            ]

            for milestone_data in milestones_data:
                if milestone_data["is_completed"]:
                    milestone_data["actual_date"] = milestone_data["planned_date"]

                ProjectMilestone.objects.create(**milestone_data)
                milestones_created += 1

        self.stdout.write(f"✓ Created {milestones_created} project milestones")

    def create_quotes(self):
        """Create quotes"""
        quotes_created = 0
        base_date = timezone.now().date()

        for i in range(10):
            client = random.choice(self.clients[:8])  # Companies only
            quote_type = random.choice(["formation", "etude", "mixte"])

            # Link to a session or project
            formation_session = None
            etude_project = None

            if quote_type == "formation" and self.sessions:
                formation_session = random.choice(
                    [s for s in self.sessions if s.status == "planifiee"][:5]
                )
            elif quote_type == "etude" and self.study_projects:
                etude_project = random.choice(
                    [p for p in self.study_projects if p.status == "brouillon"][:3]
                )

            subtotal = Decimal(random.randint(50000, 500000))
            tax_rate = Decimal("19.00")
            tax_amount = subtotal * (tax_rate / 100)
            total_amount = subtotal + tax_amount

            quote_date = base_date - timedelta(days=random.randint(1, 60))
            valid_until = quote_date + timedelta(days=30)

            quote = Quote.objects.create(
                reference=f"DEV-{str(i+1).zfill(6)}",
                client=client,
                quote_type=quote_type,
                formation_session=formation_session,
                etude_project=etude_project,
                title=f"Devis {quote_type.title()} - {client.name}",
                description=f"Proposition commerciale pour {quote_type}",
                subtotal=subtotal,
                tax_rate=tax_rate,
                tax_amount=tax_amount,
                total_amount=total_amount,
                valid_until=valid_until,
                quote_date=quote_date,
                status=random.choice(["brouillon", "envoye", "envoye", "accepte"]),
            )

            # Create quote items
            num_items = random.randint(1, 3)
            for j in range(num_items):
                QuoteItem.objects.create(
                    quote=quote,
                    description=f"Prestation {j+1}",
                    quantity=Decimal(random.randint(1, 10)),
                    unit_price=Decimal(random.randint(5000, 50000)),
                )

            quotes_created += 1

        self.stdout.write(f"✓ Created {quotes_created} quotes")

    def create_invoices(self):
        """Create invoices"""
        invoices_created = 0
        base_date = timezone.now().date()

        # Create invoices for completed sessions and projects
        completed_sessions = [s for s in self.sessions if s.status == "terminee"][:10]
        completed_projects = [p for p in self.study_projects if p.status == "termine"][
            :3
        ]

        # Invoices for formations
        for i, session in enumerate(completed_sessions):
            subtotal = session.total_revenue
            tax_rate = Decimal("19.00")
            tax_amount = subtotal * (tax_rate / 100)
            total_amount = subtotal + tax_amount

            # Random payment status
            is_paid = random.choice([True, True, False])
            amount_paid = total_amount if is_paid else Decimal("0.00")

            invoice = Invoice.objects.create(
                reference=f"FORM-{str(i+1).zfill(6)}",
                client=random.choice(self.clients[:8]),
                invoice_type="formation",
                formation_session=session,
                subtotal=subtotal,
                tax_rate=tax_rate,
                tax_amount=tax_amount,
                total_amount=total_amount,
                amount_paid=amount_paid,
                date_issued=session.end_date + timedelta(days=2),
                due_date=session.end_date + timedelta(days=32),
                status="payee" if is_paid else random.choice(["emise", "impayee"]),
                payment_terms="30 jours",
            )

            # Create invoice items
            InvoiceItem.objects.create(
                invoice=invoice,
                description=f"Formation {session.formation.name}",
                quantity=Decimal(session.enrolled_count),
                unit_price=session.effective_price_per_participant,
            )

            invoices_created += 1

        # Invoices for études
        for i, project in enumerate(completed_projects):
            subtotal = project.estimated_budget
            tax_rate = Decimal("19.00")
            tax_amount = subtotal * (tax_rate / 100)
            total_amount = subtotal + tax_amount

            is_paid = random.choice([True, False])
            amount_paid = total_amount if is_paid else Decimal("0.00")

            invoice = Invoice.objects.create(
                reference=f"ETU-{str(i+1).zfill(6)}",
                client=project.client,
                invoice_type="etude",
                etude_project=project,
                subtotal=subtotal,
                tax_rate=tax_rate,
                tax_amount=tax_amount,
                total_amount=total_amount,
                amount_paid=amount_paid,
                date_issued=project.actual_end_date + timedelta(days=5),
                due_date=project.actual_end_date + timedelta(days=35),
                status="payee" if is_paid else "emise",
                payment_terms="30 jours",
            )

            # Create invoice items
            InvoiceItem.objects.create(
                invoice=invoice,
                description=f"Étude {project.title}",
                quantity=Decimal("1"),
                unit_price=subtotal,
            )

            invoices_created += 1

        self.invoices = list(Invoice.objects.all())
        self.stdout.write(f"✓ Created {invoices_created} invoices")

    def create_payments(self):
        """Create payments for invoices"""
        payments_created = 0

        paid_invoices = [inv for inv in self.invoices if inv.status == "payee"]

        for invoice in paid_invoices:
            # Create 1-2 payments per invoice
            num_payments = random.randint(1, 2)
            remaining = invoice.total_amount

            for i in range(num_payments):
                if i == num_payments - 1:
                    # Last payment covers the rest
                    amount = remaining
                else:
                    # Partial payment
                    amount = remaining / Decimal(str(random.randint(2, 3)))
                    remaining -= amount

                # Parse payment terms (e.g., "30 jours" -> 30) or use default
                try:
                    payment_days = int(
                        "".join(filter(str.isdigit, invoice.payment_terms))
                    )
                except (ValueError, AttributeError):
                    payment_days = 30  # Default

                payment_date = invoice.date_issued + timedelta(
                    days=random.randint(5, payment_days + 10)
                )

                payment = Payment.objects.create(
                    invoice=invoice,
                    reference=f"PAY-{payments_created+1:06d}",
                    amount=amount,
                    payment_date=payment_date,
                    payment_method=random.choice(["virement", "cheque", "especes"]),
                    is_validated=True,
                    validated_by=self.users["comptable"],
                    validated_date=payment_date,
                    bank_reference=f"VIR-{random.randint(100000, 999999)}",
                )

                # Create receipt
                Receipt.objects.create(
                    reference=f"REC-{payments_created+1:06d}",
                    payment=payment,
                    amount=amount,
                )

                payments_created += 1

        self.stdout.write(f"✓ Created {payments_created} payments with receipts")

    def create_expenses(self):
        """Create general expenses"""
        expenses_created = 0
        base_date = timezone.now().date()

        expense_categories = [
            ("transport", "Déplacement formateur"),
            ("bureau", "Fournitures bureau"),
            ("telecommunication", "Abonnement internet"),
            ("marketing", "Publicité formations"),
            ("maintenance", "Maintenance équipements"),
        ]

        for i in range(25):
            category, description = random.choice(expense_categories)

            expense_date = base_date - timedelta(days=random.randint(1, 90))
            amount = Decimal(random.randint(2000, 50000))

            Expense.objects.create(
                reference=f"EXP-{i+1:06d}",
                description=description,
                category=category,
                amount=amount,
                tax_amount=(
                    amount * Decimal("0.19") if random.random() > 0.5 else Decimal("0")
                ),
                expense_date=expense_date,
                allocation_type=random.choice(["general", "formation", "etude"]),
                status=random.choice(["approuve", "approuve", "en_attente"]),
                approved_by=self.users["admin"] if random.random() > 0.3 else None,
                supplier=f"Fournisseur {random.randint(1, 10)}",
            )
            expenses_created += 1

        self.stdout.write(f"✓ Created {expenses_created} expenses")

    def create_report_templates(self):
        """Create report templates"""
        templates_data = [
            {
                "name": "Rapport Mensuel Formations",
                "description": "Rapport mensuel des activités de formation",
                "report_type": "formation",
                "created_by": self.users["resp_formation"],
                "is_public": True,
                "allowed_roles": ["administrateur", "responsable_formation"],
                "is_scheduled": True,
                "schedule_frequency": "monthly",
            },
            {
                "name": "Rapport Financier Trimestriel",
                "description": "Synthèse financière trimestrielle",
                "report_type": "financial",
                "created_by": self.users["comptable"],
                "is_public": False,
                "allowed_roles": ["administrateur", "comptable"],
                "is_scheduled": True,
                "schedule_frequency": "quarterly",
            },
            {
                "name": "Rapport Projets Études",
                "description": "État d'avancement des projets d'études",
                "report_type": "etude",
                "created_by": self.users["resp_etudes"],
                "is_public": True,
                "allowed_roles": ["administrateur", "responsable_etudes"],
                "is_scheduled": True,
                "schedule_frequency": "monthly",
            },
        ]

        templates_created = 0
        for data in templates_data:
            ReportTemplate.objects.create(**data)
            templates_created += 1

        self.stdout.write(f"✓ Created {templates_created} report templates")

    def create_dashboards(self):
        """Create user dashboards"""
        dashboards_data = [
            {
                "name": "Dashboard Admin",
                "description": "Vue d'ensemble administrateur",
                "owner": self.users["admin"],
                "is_shared": True,
                "shared_with_roles": ["administrateur"],
                "auto_refresh": True,
                "refresh_interval": 300,
            },
            {
                "name": "Dashboard Formation",
                "description": "Suivi des activités de formation",
                "owner": self.users["resp_formation"],
                "is_shared": True,
                "shared_with_roles": ["administrateur", "responsable_formation"],
                "auto_refresh": True,
                "refresh_interval": 600,
            },
            {
                "name": "Dashboard Études",
                "description": "Suivi des projets d'études",
                "owner": self.users["resp_etudes"],
                "is_shared": True,
                "shared_with_roles": ["administrateur", "responsable_etudes"],
                "auto_refresh": True,
                "refresh_interval": 600,
            },
        ]

        dashboards_created = 0
        for data in dashboards_data:
            Dashboard.objects.create(**data)
            dashboards_created += 1

        self.stdout.write(f"✓ Created {dashboards_created} dashboards")

    def create_kpi_definitions(self):
        """Create KPI definitions"""
        kpis_data = [
            {
                "name": "Taux de remplissage sessions",
                "description": "Pourcentage de remplissage des sessions de formation",
                "category": "operational",
                "calculation_method": "(Participants inscrits / Capacité max) * 100",
                "unit": "%",
                "format_type": "percentage",
                "target_value": Decimal("85.00"),
                "warning_threshold": Decimal("70.00"),
                "critical_threshold": Decimal("50.00"),
                "update_frequency": "daily",
                "created_by": self.users["resp_formation"],
            },
            {
                "name": "Chiffre d'affaires mensuel",
                "description": "CA mensuel toutes activités",
                "category": "financial",
                "calculation_method": "Somme des factures émises du mois",
                "unit": "DA",
                "format_type": "currency",
                "target_value": Decimal("2000000.00"),
                "warning_threshold": Decimal("1500000.00"),
                "critical_threshold": Decimal("1000000.00"),
                "update_frequency": "daily",
                "created_by": self.users["comptable"],
            },
            {
                "name": "Taux de satisfaction formations",
                "description": "Satisfaction moyenne des participants",
                "category": "quality",
                "calculation_method": "Moyenne des notes de satisfaction /5",
                "unit": "/5",
                "format_type": "number",
                "target_value": Decimal("4.00"),
                "warning_threshold": Decimal("3.50"),
                "critical_threshold": Decimal("3.00"),
                "update_frequency": "weekly",
                "created_by": self.users["resp_formation"],
            },
            {
                "name": "Taux de réalisation projets études",
                "description": "Pourcentage de projets livrés dans les délais",
                "category": "operational",
                "calculation_method": "(Projets livrés à temps / Total projets) * 100",
                "unit": "%",
                "format_type": "percentage",
                "target_value": Decimal("90.00"),
                "warning_threshold": Decimal("80.00"),
                "critical_threshold": Decimal("70.00"),
                "update_frequency": "weekly",
                "created_by": self.users["resp_etudes"],
            },
        ]

        self.kpis = []
        for data in kpis_data:
            kpi = KPIDefinition.objects.create(**data)
            self.kpis.append(kpi)

        self.stdout.write(f"✓ Created {len(kpis_data)} KPI definitions")

    def create_kpi_values(self):
        """Create KPI historical values"""
        values_created = 0
        base_date = timezone.now()

        # Create 12 months of history for each KPI
        for kpi in self.kpis:
            for month_offset in range(12):
                period_end = base_date - timedelta(days=30 * month_offset)
                period_start = period_end - timedelta(days=30)

                # Generate realistic values based on KPI
                if "remplissage" in kpi.name.lower():
                    value = Decimal(random.randint(60, 95))
                elif "chiffre" in kpi.name.lower():
                    value = Decimal(random.randint(1200000, 2500000))
                elif "satisfaction" in kpi.name.lower():
                    value = Decimal(random.uniform(3.5, 4.8))
                elif "réalisation" in kpi.name.lower():
                    value = Decimal(random.randint(75, 95))
                else:
                    value = Decimal(random.randint(50, 100))

                KPIValue.objects.create(
                    kpi=kpi,
                    value=value,
                    period_start=period_start,
                    period_end=period_end,
                )
                values_created += 1

        self.stdout.write(f"✓ Created {values_created} KPI values")

    def create_activity_logs(self):
        """Create sample activity logs"""
        activities = [
            ("Création de session", "session"),
            ("Inscription participant", "enrollment"),
            ("Modification formation", "formation"),
            ("Création projet étude", "project"),
            ("Émission facture", "invoice"),
            ("Validation paiement", "payment"),
            ("Consultation rapport", "report"),
            ("Export données", "export"),
        ]

        logs_created = 0
        for _ in range(50):
            action, content_type = random.choice(activities)
            user = random.choice(list(self.users.values()))

            ActivityLog.objects.create(
                user=user,
                action=action,
                content_type=content_type,
                object_id=str(random.randint(1, 100)),
                description=f"{action} effectuée par {user.get_full_name()}",
                ip_address=f"41.100.{random.randint(1, 255)}.{random.randint(1, 255)}",
                timestamp=timezone.now() - timedelta(days=random.randint(0, 30)),
            )
            logs_created += 1

        self.stdout.write(f"✓ Created {logs_created} activity logs")

    def create_login_history(self):
        """Create login history"""
        logins_created = 0

        for user in self.users.values():
            # Create 5-15 login records per user
            num_logins = random.randint(5, 15)

            for _ in range(num_logins):
                LoginHistory.objects.create(
                    user=user,
                    ip_address=f"41.100.{random.randint(1, 255)}.{random.randint(1, 255)}",
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                    success=random.choice([True, True, True, False]),  # 75% success
                    session_key=f"session_{random.randint(100000, 999999)}",
                    created_at=timezone.now() - timedelta(days=random.randint(0, 60)),
                )
                logins_created += 1

        self.stdout.write(f"✓ Created {logins_created} login history records")

    def create_resource_allocations(self):
        """Create resource allocations"""
        allocations_created = 0

        # Allocate trainers to sessions
        for session in random.sample(self.sessions, min(20, len(self.sessions))):
            if session.trainer:
                ResourceAllocation.objects.create(
                    resource_type="trainer",
                    trainer=session.trainer,
                    start_date=session.start_date,
                    end_date=session.end_date,
                    allocation_percentage=100,
                    formation_session=session,
                    status=session.status,
                )
                allocations_created += 1

        # Allocate engineers to projects
        for project in self.study_projects:
            for team_member in project.team_members.all():
                ResourceAllocation.objects.create(
                    resource_type="engineer",
                    engineer=team_member.engineer,
                    start_date=team_member.start_date,
                    end_date=team_member.end_date or project.planned_end_date,
                    allocation_percentage=team_member.allocation_percentage,
                    etude_project=project,
                    status="en_cours" if team_member.is_active else "terminee",
                )
                allocations_created += 1

        self.stdout.write(f"✓ Created {allocations_created} resource allocations")

    def print_summary(self):
        """Print summary of created data"""
        self.stdout.write("\n" + "=" * 70)
        self.stdout.write(self.style.SUCCESS("DATABASE POPULATION SUMMARY"))
        self.stdout.write("=" * 70)

        # Core & Accounts
        self.stdout.write(self.style.WARNING("\n📊 Core & Accounts:"))
        self.stdout.write(f"  Users: {User.objects.count()}")
        self.stdout.write(f"  User Profiles: {UserProfile.objects.count()}")
        self.stdout.write(f"  Login History: {LoginHistory.objects.count()}")
        self.stdout.write(f"  Activity Logs: {ActivityLog.objects.count()}")

        # Resources
        self.stdout.write(self.style.WARNING("\n👥 Resources:"))
        self.stdout.write(f"  Trainers: {Trainer.objects.count()}")
        self.stdout.write(f"  Engineers: {Engineer.objects.count()}")
        self.stdout.write(f"  Equipment: {Equipment.objects.count()}")
        self.stdout.write(
            f"  Equipment Maintenance: {EquipmentMaintenance.objects.count()}"
        )
        self.stdout.write(
            f"  Resource Allocations: {ResourceAllocation.objects.count()}"
        )

        # Clients
        self.stdout.write(self.style.WARNING("\n🏢 Clients:"))
        self.stdout.write(f"  Clients: {Client.objects.count()}")
        self.stdout.write(f"  Participants: {Participant.objects.count()}")
        self.stdout.write(f"  Client Contacts: {ClientContact.objects.count()}")
        self.stdout.write(f"  Client Interactions: {ClientInteraction.objects.count()}")

        # Formations
        self.stdout.write(self.style.WARNING("\n🎓 Formations:"))
        self.stdout.write(
            f"  Formation Categories: {FormationCategory.objects.count()}"
        )
        self.stdout.write(f"  Formations: {Formation.objects.count()}")
        self.stdout.write(f"  Training Rooms: {TrainingRoom.objects.count()}")
        self.stdout.write(f"  Sessions: {Session.objects.count()}")
        self.stdout.write(f"  Enrollments: {Enrollment.objects.count()}")
        self.stdout.write(f"  Session Materials: {SessionMaterial.objects.count()}")
        self.stdout.write(f"  Session Equipment: {SessionEquipment.objects.count()}")

        # Studies
        self.stdout.write(self.style.WARNING("\n🔬 Studies/Études:"))
        self.stdout.write(f"  Study Types: {StudyType.objects.count()}")
        self.stdout.write(f"  Study Projects: {StudyProject.objects.count()}")
        self.stdout.write(f"  Project Phases: {ProjectPhase.objects.count()}")
        self.stdout.write(f"  Deliverables: {Deliverable.objects.count()}")
        self.stdout.write(f"  Project Expenses: {ProjectExpense.objects.count()}")
        self.stdout.write(f"  Project Teams: {ProjectTeam.objects.count()}")
        self.stdout.write(f"  Project Milestones: {ProjectMilestone.objects.count()}")

        # Financial
        self.stdout.write(self.style.WARNING("\n💰 Financial:"))
        self.stdout.write(f"  Quotes: {Quote.objects.count()}")
        self.stdout.write(f"  Quote Items: {QuoteItem.objects.count()}")
        self.stdout.write(f"  Invoices: {Invoice.objects.count()}")
        self.stdout.write(f"  Invoice Items: {InvoiceItem.objects.count()}")
        self.stdout.write(f"  Payments: {Payment.objects.count()}")
        self.stdout.write(f"  Receipts: {Receipt.objects.count()}")
        self.stdout.write(f"  Expenses: {Expense.objects.count()}")

        # Reporting
        self.stdout.write(self.style.WARNING("\n📈 Reporting:"))
        self.stdout.write(f"  Report Templates: {ReportTemplate.objects.count()}")
        self.stdout.write(f"  Dashboards: {Dashboard.objects.count()}")
        self.stdout.write(f"  KPI Definitions: {KPIDefinition.objects.count()}")
        self.stdout.write(f"  KPI Values: {KPIValue.objects.count()}")

        self.stdout.write("\n" + "=" * 70)
        self.stdout.write(self.style.SUCCESS("\n🔑 Test Login Credentials:"))
        self.stdout.write(
            "  Admin:      username: admin           | password: password123"
        )
        self.stdout.write(
            "  Formation:  username: resp_formation  | password: password123"
        )
        self.stdout.write(
            "  Études:     username: resp_etudes     | password: password123"
        )
        self.stdout.write(
            "  Comptable:  username: comptable       | password: password123"
        )
        self.stdout.write(
            "  Formateur:  username: formateur1      | password: password123"
        )
        self.stdout.write(
            "  Ingénieur:  username: ingenieur1      | password: password123"
        )
        self.stdout.write("=" * 70 + "\n")
