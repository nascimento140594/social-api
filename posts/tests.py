from django.contrib.auth.models import User

from rest_framework import status
from rest_framework.test import APITestCase

from posts.models import Post


class PostTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="john",
            password="12345678",
        )

        response = self.client.post(
            "/api/token/",
            {
                "username": "john",
                "password": "12345678",
            },
            format="json",
        )

        self.token = response.data["access"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.token}"
        )

    def test_create_post(self):
        response = self.client.post(
            "/api/posts/",
            {
                "content": "Hello World",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            Post.objects.count(),
            1,
        )

    def test_create_empty_post(self):
        response = self.client.post(
            "/api/posts/",
            {
                "content": "",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_list_posts(self):
        Post.objects.create(
            author=self.user,
            content="First Post",
        )

        response = self.client.get(
            "/api/posts/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            len(response.data["results"]),
            1,
        )

    def test_update_post(self):
        post = Post.objects.create(
            author=self.user,
            content="Old",
        )

        response = self.client.patch(
            f"/api/posts/{post.id}/",
            {
                "content": "New Content",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_delete_post(self):
        post = Post.objects.create(
            author=self.user,
            content="Delete me",
        )

        response = self.client.delete(
            f"/api/posts/{post.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )
