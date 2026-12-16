from pydantic import BaseModel


class ReferralLinkAddDTO(BaseModel):
    comment: str


class ReferralLinkDTO(ReferralLinkAddDTO):
    referral_link_id: int
