from django.contrib.auth.models import User

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from posts.models import Post
from interactions.models import Follow, Like


class BasePostTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="john",
            email="john@test.com",
            password="StrongPass123",
        )

        self.user2 = User.objects.create_user(
            username="mary",
            email="mary@test.com",
            password="StrongPass123",
        )

        self.post = Post.objects.create(
            author=self.user,
            content="First post"
        )

    def authenticate(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )


class PostCRUDTests(BasePostTest):

    def test_create_post(self):
        self.authenticate(self.user)

        response = self.client.post(
            "/api/posts/",
            {
                "content": "New Post"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            Post.objects.count(),
            2
        )

    def test_create_post_without_login(self):
        response = self.client.post(
            "/api/posts/",
            {
                "content": "New Post"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_list_posts(self):
        self.authenticate(self.user)

        response = self.client.get("/api/posts/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            1
        )

    def test_retrieve_post(self):
        self.authenticate(self.user)

        response = self.client.get(
            f"/api/posts/{self.post.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["content"],
            "First post"
        )

    def test_update_own_post(self):
        self.authenticate(self.user)

        response = self.client.patch(
            f"/api/posts/{self.post.id}/",
            {
                "content": "Updated"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.post.refresh_from_db()

        self.assertEqual(
            self.post.content,
            "Updated"
        )

    def test_update_other_user_post(self):
        self.authenticate(self.user2)

        response = self.client.patch(
            f"/api/posts/{self.post.id}/",
            {
                "content": "Hack"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_delete_own_post(self):
        self.authenticate(self.user)

        response = self.client.delete(
            f"/api/posts/{self.post.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Post.objects.filter(
                id=self.post.id
            ).exists()
        )

    def test_delete_other_user_post(self):
        self.authenticate(self.user2)

        response = self.client.delete(
            f"/api/posts/{self.post.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )


class PostValidationTests(BasePostTest):

    def test_create_empty_post(self):
        self.authenticate(self.user)

        response = self.client.post(
            "/api/posts/",
            {
                "content": ""
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_search_post(self):
        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/?search=First"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            1
        )

    def test_filter_by_author(self):
        self.authenticate(self.user)

        response = self.client.get(
            f"/api/posts/?author={self.user.id}"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_order_posts(self):
        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/?ordering=-created_at"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


class PostLikeTests(BasePostTest):

    def test_like_post(self):
        self.authenticate(self.user2)

        response = self.client.post(
            f"/api/posts/{self.post.id}/like/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Like.objects.filter(
                user=self.user2,
                post=self.post,
            ).exists()
        )

    def test_like_same_post_twice(self):
        Like.objects.create(
            user=self.user2,
            post=self.post,
        )

        self.authenticate(self.user2)

        response = self.client.post(
            f"/api/posts/{self.post.id}/like/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_like_requires_authentication(self):
        response = self.client.post(
            f"/api/posts/{self.post.id}/like/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_unlike_post(self):
        Like.objects.create(
            user=self.user2,
            post=self.post,
        )

        self.authenticate(self.user2)

        response = self.client.delete(
            f"/api/posts/{self.post.id}/unlike/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Like.objects.filter(
                user=self.user2,
                post=self.post,
            ).exists()
        )

    def test_unlike_without_like(self):
        self.authenticate(self.user2)

        response = self.client.delete(
            f"/api/posts/{self.post.id}/unlike/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_unlike_requires_authentication(self):
        response = self.client.delete(
            f"/api/posts/{self.post.id}/unlike/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class FeedTests(BasePostTest):

    def setUp(self):
        super().setUp()

        self.post2 = Post.objects.create(
            author=self.user2,
            content="Mary post"
        )

    def test_feed_returns_followed_users_posts(self):
        Follow.objects.create(
            follower=self.user,
            following=self.user2,
        )

        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/feed/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            1
        )

        self.assertEqual(
            response.data["results"][0]["content"],
            "Mary post"
        )

    def test_feed_empty_when_not_following_anyone(self):
        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/feed/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            0
        )

    def test_feed_requires_authentication(self):
        response = self.client.get(
            "/api/posts/feed/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_feed_with_multiple_followed_users(self):
        user3 = User.objects.create_user(
            username="paul",
            email="paul@test.com",
            password="StrongPass123",
        )

        Post.objects.create(
            author=user3,
            content="Paul post"
        )

        Follow.objects.create(
            follower=self.user,
            following=self.user2,
        )

        Follow.objects.create(
            follower=self.user,
            following=user3,
        )

        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/feed/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            2
        )

    def test_feed_does_not_return_unfollowed_posts(self):
        user3 = User.objects.create_user(
            username="lucas",
            email="lucas@test.com",
            password="StrongPass123",
        )

        Post.objects.create(
            author=user3,
            content="Lucas post"
        )

        Follow.objects.create(
            follower=self.user,
            following=self.user2,
        )

        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/feed/"
        )

        contents = [
            post["content"]
            for post in response.data["results"]
        ]

        self.assertIn(
            "Mary post",
            contents
        )

        self.assertNotIn(
            "Lucas post",
            contents
        )


class PostOrderingTests(BasePostTest):

    def setUp(self):
        super().setUp()

        self.post2 = Post.objects.create(
            author=self.user,
            content="Second post"
        )

    def test_ordering_desc(self):
        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/?ordering=-created_at"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            2
        )

    def test_ordering_asc(self):
        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/?ordering=created_at"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            2
        )

    def test_search_without_result(self):
        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/?search=xxxxxxxx"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            0
        )

    def test_filter_invalid_author(self):
        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/?author=99999"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data["results"]),
            0
        )


class PostPermissionTests(BasePostTest):

    def test_authenticated_can_list(self):
        self.authenticate(self.user)

        response = self.client.get(
            "/api/posts/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_authenticated_can_retrieve(self):
        self.authenticate(self.user)

        response = self.client.get(
            f"/api/posts/{self.post.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_unauthenticated_cannot_create(self):
        response = self.client.post(
            "/api/posts/",
            {
                "content": "test"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_unauthenticated_cannot_update(self):
        response = self.client.patch(
            f"/api/posts/{self.post.id}/",
            {
                "content": "updated"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_unauthenticated_cannot_delete(self):
        response = self.client.delete(
            f"/api/posts/{self.post.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class PostModelTests(BasePostTest):

    def test_post_created_with_correct_author(self):
        self.assertEqual(
            self.post.author,
            self.user
        )

    def test_post_content(self):
        self.assertEqual(
            self.post.content,
            "First post"
        )

    def test_post_string(self):
        self.assertTrue(
            str(self.post)
        )

    def test_multiple_posts(self):
        Post.objects.create(
            author=self.user,
            content="Another"
        )

        self.assertEqual(
            Post.objects.count(),
            2
        )
