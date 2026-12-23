from pydantic import BaseModel
fom typing import Optional


class RegisterIn(BaseModel):
    full_name: str
        username: str
            email: Optional[str] = None
                phone: Optional[str] = None
                    password: str


                    class LoginIn(BaseModel):
                        identifier: str
                            password: str


                            class TokenOut(BaseModel):
                                token: str
                                    user_id: int
                                        username: str
                                            full_name: str


                                            class UserOut(BaseModel):
                                                id: int
                                                    full_name: str
                                                        username: str
                                                            email: Optional[str] = None
                                                                bio: str = ""
                                                                    location: Optional[str] = None
                                                                        xp: int = 0
                                                                            level: int = 1

                                                                                class Config:
                                                                                        from_attributes = True


                                                                                        class PostIn(BaseModel):
                                                                                            content: str
                                                                                                image_url: Optional[str] = None


                                                                                                class CommentIn(BaseModel):
                                                                                                    content: str


                                                                                                    class SkillIn(BaseModel):
                                                                                                        name: str
                                                                                                            category: str
                                                                                                                level: int = 1


                                                                                                                class ChallengeIn(BaseModel):
                                                                                                                    title: str
                                                                                                                        description: Optional[str] = ""
                                                                                                                            category: str
                                                                                                                                xp_reward: int = 10
                                                                                                                                    days: int = 7


                                                                                                                                    class ActionRequestIn(BaseModel):
                                                                                                                                        title: str
                                                                                                                                            description: Optional[str] = ""
                                                                                                                                                category: str


                                                                                                                                                class ActionOfferIn(BaseModel):
                                                                                                                                                    message: str
                                                                                                                                                        price: int = 0


                                                                                                                                                        class OpportunityIn(BaseModel):
                                                                                                                                                            title: str
                                                                                                                                                                description: Optional[str] = ""
                                                                                                                                                                    category: str
                                                                                                                                                                        location: Optional[str] = ""
                                                                                                                                                                            budget: int = 0


                                                                                                                                                                            class ApplicationIn(BaseModel):
                                                                                                                                                                                message: str


                                                                                                                                                                                class BusinessIn(BaseModel):
                                                                                                                                                                                    name: str
                                                                                                                                                                                        category: str
                                                                                                                                                                                            description: Optional[str] = ""
                                                                                                                                                                                                address: Optional[str] = ""
                                                                                                                                                                                                    phone: Optional[str] = ""


                                                                                                                                                                                                    class ListingIn(BaseModel):
                                                                                                                                                                                                        title: str
                                                                                                                                                                                                            description: Optional[str] = ""
                                                                                                                                                                                                                category: str
                                                                                                                                                                                                                    price: int = 0


                                                                                                                                                                                                                            class QRIn(BaseModel):
                                                                                                                                                                                                                                text: str
                                                                                                                                                                                                                                   

                                                                                                                                                                                                                                   class AIChatIn(BaseModel):
                                                                                                                                                                                                                                        prompt: str
                                                                                                                                                                                                                                            mode: str = "write"
                                                                                                                                                                                                                                                provider: str = ""       # groq | openai | gemini | claude | perplexity
                                                                                                                                                                                                                                                    api_key: str = ""
                                                                                                                                                                                                                                                        model: str = ""