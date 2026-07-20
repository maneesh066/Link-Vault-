from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from vault.models import Category, Section, SubCategory, ContentItem, validate_file_size
from vault.forms import SignUpForm, SectionForm, ContentItemForm

class AuthenticationTestCase(TestCase):
    def test_signup_form_validation(self):
        form_data = {
            'email': 'invalid-email',
            'password': 'password123',
            'confirm_password': 'password123'
        }
        form = SignUpForm(data=form_data)
        self.assertFalse(form.is_valid())

        form_data = {
            'email': 'user@example.com',
            'password': 'password123',
            'confirm_password': 'password123'
        }
        form = SignUpForm(data=form_data)
        self.assertTrue(form.is_valid())
        user = form.save()
        self.assertEqual(user.username, 'user@example.com')

    def test_signup_password_mismatch(self):
        form_data = {
            'email': 'user2@example.com',
            'password': 'password123',
            'confirm_password': 'different_password'
        }
        form = SignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('confirm_password', form.errors)
        self.assertEqual(form.errors['confirm_password'], ["Passwords do not match. Please verify both passwords."])

class SectionAndStudyVaultTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student@example.com', email='student@example.com', password='password123')
        self.category = Category.objects.create(name='Programming', user=self.user)
        self.section = Section.objects.create(user=self.user, category=self.category, title='Python Study')
        self.sub_cat = SubCategory.objects.create(section=self.section, name='Module 1')



    def test_export_section_markdown(self):
        self.client.login(username='student@example.com', password='password123')
        ContentItem.objects.create(
            user=self.user, section=self.section, sub_category=self.sub_cat,
            title='Study Item', item_type='LINK', link_url='https://example.com'
        )
        response = self.client.get(reverse('export_section', args=[self.section.id]) + '?format=md')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '# Python Study')
        self.assertContains(response, 'https://example.com')

class FileValidationTestCase(TestCase):
    def test_file_size_limit_validation(self):
        small_file = SimpleUploadedFile("small.txt", b"Hello, World!")
        try:
            validate_file_size(small_file)
        except ValidationError:
            self.fail("validate_file_size raised ValidationError unexpectedly!")

class SharingTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='sharer@example.com', email='sharer@example.com', password='password123')
        self.item = ContentItem.objects.create(
            user=self.user,
            title='Secret Document',
            item_type='LINK',
            link_url='https://private-docs.com',
            is_shared=False
        )

    def test_shared_access_workflow(self):
        response = self.client.get(reverse('shared_item', args=[self.item.share_token]))
        self.assertEqual(response.status_code, 404)

        self.client.login(username='sharer@example.com', password='password123')
        self.client.post(reverse('toggle_share', args=[self.item.id]))
        self.item.refresh_from_db()
        self.assertTrue(self.item.is_shared)

        self.client.logout()
        response = self.client.get(reverse('shared_item', args=[self.item.share_token]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Secret Document')
