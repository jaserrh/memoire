from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
import os
from django.conf import settings
from typing import Optional, List
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Profile,TD, TP , Course , Exam , ExamEvaluation, Conversation, ChatMessage
)
from .serializers import (
    UserSerializer,
    ProfileSerializer,
    TDSerializer,
    TPSerializer,
    CourseSerializer,
    ExamSerializer,
    ExamEvaluationSerializer,
    ConversationSerializer,

)


# ============================================
# AUTHENTICATION VIEWS
# ============================================

class UserCreateView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        user_serializer = self.get_serializer(data=request.data)
        if not user_serializer.is_valid():
            return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = user_serializer.save()

        profile_data = {
            "user": user.id,
            "phone_number": request.data.get("phone_number", ""),
            "avatar": request.FILES.get("avatar"),
        }

        profile_serializer = ProfileSerializer(data=profile_data)
        if not profile_serializer.is_valid():
            user.delete()
            return Response(profile_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        profile_serializer.save()

        return Response(
            {"user": user_serializer.data, "profile": profile_serializer.data},
            status=status.HTTP_201_CREATED,
        )


class UserLoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(username=username, password=password)
        if not user:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        login(request, user)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key}, status=status.HTTP_200_OK)


class ProfileDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user
        profile = get_object_or_404(Profile, user=user)
        return Response(
            {"user": UserSerializer(user).data, "profile": ProfileSerializer(profile).data},
            status=status.HTTP_200_OK,
        )

    def put(self, request, *args, **kwargs):
        print('data in profile update',request.data)
        user = request.user
        profile = get_object_or_404(Profile, user=user)

        user_data = {
            "first_name": request.data.get("user[first_name]", user.first_name),
            "last_name": request.data.get("user[last_name]", user.last_name),
            "email": request.data.get("user[email]", user.email),
        }

        profile_data = {
            "phone_number": request.data.get("profile[phone_number]", profile.phone_number),
        }

        if "profile[avatar]" in request.FILES:
            profile_data["avatar"] = request.FILES["profile[avatar]"]
        elif request.data.get("profile[avatar]") == "":
            if profile.avatar:
                profile.avatar.delete(save=False)
                profile.avatar = None
                profile.save(update_fields=["avatar"])

        user_serializer = UserSerializer(user, data=user_data, partial=True)
        profile_serializer = ProfileSerializer(profile, data=profile_data, partial=True)

        if user_serializer.is_valid() and profile_serializer.is_valid():
            user_serializer.save()
            profile_serializer.save()

            print('response data in profile update', {"user": user_serializer.data, "profile": profile_serializer.data})

            return Response(
                {"user": user_serializer.data, "profile": profile_serializer.data},
                status=status.HTTP_200_OK,
            )


        return Response(
            {"user_errors": user_serializer.errors, "profile_errors": profile_serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

# import time
#
# class TdGenerationView(APIView):
#     permission_classes = [AllowAny]
#     def post(self , request):
#         print(request.data)
#
#         prompt = request.data.get("prompt")
#         print('prompt:\n',prompt)
#         chapitre = request.data.get("chapitre")
#         print('chapitre:\n',chapitre)
#
#         time.sleep(3)
#         #print prompt and chapitre
#         td_generation_result = "this is placeholder from td-generation"
#         print('td_generation_result:\n',td_generation_result)
#         return Response({"result": td_generation_result}, status=status.HTTP_200_OK)



import time

class TdGenerationView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self , request):
        print('request.user',request.user)
        print(request.data)

        text = request.data.get("prompt")
        print('text:\n',text)
        chapitre = request.data.get("chapitre")
        print('chapitre:\n',chapitre)

        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_core.prompts import ChatPromptTemplate
        from pydantic import BaseModel, Field
        import os

        from dotenv import load_dotenv

        load_dotenv()

        os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

        class TDGeneration(BaseModel):
            """Schema for generated TD (Travaux Dirigés)."""
            td: str = Field(description="TD.")

        llm = ChatGoogleGenerativeAI(
            # model="gemini-1.5-pro",
            model="gemini-3-flash-preview",
            # model="gemini-2.0-flash",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
            # other params...
        )

        structured_llm = llm.with_structured_output(TDGeneration)
        system_prompt = """
        You generate a structured TD (Travaux Dirigés) for university students based on teacher instructions and course chapter.

        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{text}\nChapter text :\n{chapter}")
        ])

        chain = prompt | structured_llm


        result = chain.invoke({"text": text, "chapter": chapitre})
        print(result.td)
        #print prompt and chapitre
        td_generation_result = result.td
        # td_generation_result = "test td_generation_result"
        print('td_generation_result:\n',td_generation_result)
        TD.objects.create(
            user = request.user,
            prompt = text,
            chapitre = chapitre,
            generated_td = td_generation_result,
        )
        return Response({"result": td_generation_result}, status=status.HTTP_200_OK)

    




# class TpGenerationView(APIView):
#     permission_classes = [AllowAny]
#     def post(self , request):
#         print(request.data)
#
#         prompt = request.data.get("prompt")
#         print('prompt:\n',prompt)
#         chapitre = request.data.get("chapitre")
#         print('chapitre:\n',chapitre)
#
#         time.sleep(3)
#         #print prompt and chapitre
#         tp_generation_result = "this is placeholder from tp-generation"
#         print('tp_generation_result:\n',tp_generation_result)
#         return Response({"result": tp_generation_result}, status=status.HTTP_200_OK)


class TpGenerationView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self , request):
        print('request.user',request.user)
        print(request.data)

        text = request.data.get("prompt")
        print('text:\n',text)
        chapitre = request.data.get("chapitre")
        print('chapitre:\n',chapitre)

        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_core.prompts import ChatPromptTemplate
        from pydantic import BaseModel, Field
        import os

        from dotenv import load_dotenv

        load_dotenv()

        os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

        class TPGeneration(BaseModel):
            """Schema for generated TP (Travaux Pratiques)."""
            tp: str = Field(description="TP.")

        llm = ChatGoogleGenerativeAI(
            # model="gemini-1.5-pro",
            model="gemini-3-flash-preview",
            # model="gemini-2.0-flash",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
            # other params...
        )

        structured_llm = llm.with_structured_output(TPGeneration)
        system_prompt = """
        You generate a structured TP (Travaux Pratiques) for university students based on teacher instructions and course chapter.

        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{text}\nChapter text :\n{chapter}")
        ])

        chain = prompt | structured_llm


        result = chain.invoke({"text": text, "chapter": chapitre})
        print(result.tp)
        #print prompt and chapitre
        tp_generation_result = result.tp
        # tp_generation_result = "test tp_generation_result"
        print('tp_generation_result:\n',tp_generation_result)
        TP.objects.create(
            user = request.user,
            prompt = text,
            chapitre = chapitre,
            generated_tp = tp_generation_result,
        )
        print('\n\n',{"result": tp_generation_result})
        return Response({"result": tp_generation_result}, status=status.HTTP_200_OK)

class CourseGenerationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        print(request.data)

        text = request.data.get("text")
        print('text:\n', text)
        plan = request.data.get("plan")
        print('plan:\n', plan)

        time.sleep(3)

        course_generation_result = "this is placeholder from course-generation"
        print('course_generation_result:\n', course_generation_result)
        return Response({"result": course_generation_result}, status=status.HTTP_200_OK)

class CourseGenerationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        print(request.data)

        text = request.data.get("text")
        plan = request.data.get("plan")

        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_core.prompts import ChatPromptTemplate
        from pydantic import BaseModel, Field
        from typing import List
        import os
        from dotenv import load_dotenv

        load_dotenv()
        os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

        # ============ SCHEMAS ============

        class Section(BaseModel):
            title: str = Field(description="Titre de la section")
            description: str = Field(description="Description brève du contenu attendu")

        class CoursePlan(BaseModel):
            sections: List[Section] = Field(description="Liste ordonnée des sections du cours")

        class SectionContent(BaseModel):
            content: str = Field(description="Le contenu détaillé de cette section")

        # ============ LLM ============

        llm = ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
        )

        # ============ CHAIN 1 : Plan ============

        structured_llm_plan = llm.with_structured_output(CoursePlan)

        system_prompt_plan = """
        You generate a structured course plan based on the user's topic and plan instructions.
        Output: Introduction, Chapter 1 with sub-sections, Chapter 2 with sub-sections, ..., Conclusion.
        Each section must have a title and a brief description.
        """

        prompt_plan = ChatPromptTemplate.from_messages([
            ("system", system_prompt_plan),
            ("human", "Topic: {text}\nPlan instructions: {plan}")
        ])

        chain_plan = prompt_plan | structured_llm_plan

        # ============ CHAIN 2 : Content ============

        structured_llm_content = llm.with_structured_output(SectionContent)

        system_prompt_content = """
        You generate the detailed content for ONE section of a university course.
        Write only the content for the given section. Do not include other sections.
        """

        prompt_content = ChatPromptTemplate.from_messages([
            ("system", system_prompt_content),
            ("human", "Section title: {title}\nSection description: {description}")
        ])

        chain_content = prompt_content | structured_llm_content

        # ============ EXECUTION ============

        # Step 1 : Générer le plan
        plan_result = chain_plan.invoke({"text": text, "plan": plan})
        print("Plan generated:", [s.title for s in plan_result.sections])

        # Step 2 : Générer le contenu section par section
        course_parts = []
        for section in plan_result.sections:
            print(f"Generating: {section.title}...")
            section_result = chain_content.invoke({
                "title": section.title,
                "description": section.description
            })
            course_parts.append({
                "title": section.title,
                "content": section_result.content
            })

        # Step 3 : Assembler
        full_course = ""
        for part in course_parts:
            full_course += f"\n\n## {part['title']}\n\n{part['content']}"

        print('full_course generated')

        Course.objects.create(
            user=request.user,
            text=text,
            plan=plan,
            generated_course=full_course,
        )

        return Response({"result": full_course}, status=status.HTTP_200_OK)

# import json
# class PlanGenerationView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         print(request.data)

#         text = request.data.get("text")
#         print('text:\n', text)
#         plan = request.data.get("plan")
#         print('plan:\n', plan)

#         # time.sleep(3)

#         plan_generation_result = {
#             "sections": [
#                 {
#                     "level_label": "",
#                     "title": "Introduction",
#                     "description": "Présentation des Large Language Models (LLM) et de l'importance cruciale de la structuration des données pour l'interopérabilité logicielle.",
#                     "sections": None
#                 },
#                 # {
#                 #     "level_label": "Chapitre 1",
#                 #     "title": "Fondamentaux des LLM et de Pydantic",
#                 #     "description": "Exploration de la problématique des sorties textuelles non structurées et introduction à Pydantic pour la validation de données.",
#                 #     "sections": [
#                 #         {
#                 #             "level_label": "1",
#                 #             "title": "Le défi de l'imprévisibilité des sorties LLM",
#                 #             "description": "Analyse des limites des réponses en langage naturel pour les systèmes informatiques et besoin de schémas de données stricts.",
#                 #             "sections": None
#                 #         },
#                 #         {
#                 #             "level_label": "2",
#                 #             "title": "Pydantic pour la structuration de données",
#                 #             "description": "Apprentissage de la définition de modèles de données, de la validation automatique et de la conversion de JSON en objets Python.",
#                 #             "sections": None
#                 #         }
#                 #     ]
#                 # },
#                 # {
#                 #     "level_label": "Chapitre 2",
#                 #     "title": "Intégration et Orchestration avec LangChain",
#                 #     "description": "Mise en œuvre de LangChain pour lier les modèles de langage aux schémas Pydantic via des parseurs spécialisés.",
#                 #     "sections": [
#                 #         {
#                 #             "level_label": "1",
#                 #             "title": "Architecture de LangChain et gestion des Prompts",
#                 #             "description": "Comprendre comment structurer les instructions (Prompt Templates) pour guider le LLM vers un format de réponse spécifique.",
#                 #             "sections": None
#                 #         },
#                 #         {
#                 #             "level_label": "2",
#                 #             "title": "Utilisation des Output Parsers Pydantic",
#                 #             "description": "Mise en pratique de l'extraction de données structurées en utilisant les PydanticOutputParser pour garantir la conformité des résultats.",
#                 #             "sections": None
#                 #         }
#                 #     ]
#                 # },
#                 # {
#                 #     "level_label": "",
#                 #     "title": "Conclusion",
#                 #     "description": "Synthèse des avantages de l'approche typée pour le développement d'applications basées sur l'IA et perspectives sur les agents autonomes.",
#                 #     "sections": None
#                 # }
#             ]
#         }
#         # print('plan_generation_result:\n', plan_generation_result)
#         print('plan_generation_result:\n', json.dumps(plan_generation_result , indent = 2, ensure_ascii=False))
#         return Response({"plan": plan_generation_result["sections"]}, status=status.HTTP_200_OK)

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List , Optional
import os

from dotenv import load_dotenv

load_dotenv()

os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")


# ============================================
# LLM
# ============================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview",
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2,
)

import json
class PlanGenerationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        print(request.data)

        text = request.data.get("text")
        print('text:\n', text)
        plan = request.data.get("plan")
        print('plan:\n', plan)

        # ============================================
        # SCHEMAS
        # ============================================

        class SubSubSection(BaseModel):
            """Sous-sous-section (niveau a, b, c)."""
            level_label: str = Field(description="Label: 'a', 'b', 'c'...")
            title: str = Field(description="Titre de la sous-sous-section")
            description: str = Field(description="Description brève du contenu")

        class SubSection(BaseModel):
            """Sous-section (niveau 1, 2, 3)."""
            level_label: str = Field(description="Label: '1', '2', '3'...")
            title: str = Field(description="Titre de la sous-section")
            description: str = Field(description="Description brève du contenu")
            sections: Optional[List[SubSubSection]] = Field(default=None, description="Sous-sous-sections")

        class Chapter(BaseModel):
            """Chapitre du cours."""
            level_label: str = Field(
                description="Label: 'Chapitre 1', 'Chapitre 2'... ou '' pour Introduction/Conclusion")
            title: str = Field(description="Titre du chapitre")
            description: str = Field(description="Description brève du contenu")
            sections: Optional[List[SubSection]] = Field(default=None, description="Sous-sections du chapitre")

        class CoursePlan(BaseModel):
            """Plan structuré du cours."""
            sections: List[Chapter] = Field(
                description="Liste ordonnée: Introduction, Chapitre 1, Chapitre 2, ..., Conclusion")

        # ============================================
        # CHAIN 1 : Génération du Plan
        # ============================================

        structured_llm_plan = llm.with_structured_output(CoursePlan)

        system_prompt_plan = """
        You generate a structured course plan (table of contents) based on the user's topic and optional plan instructions.

        IMPORTANT: The output MUST be nested, NOT flat. Sub-sections go INSIDE their parent's "sections" field.

        Structure:
        - Top level sections array contains ONLY: Introduction, Chapitre 1, Chapitre 2, ..., Conclusion
        - Each Chapitre has its sub-sections nested inside its "sections" field with level_label "1", "2", "3"...
        - Each sub-section can have further nested sub-sub-sections with level_label "a", "b", "c"...
        - Leaf sections (no children) must have sections: null

        Example structure:
        {{
          "sections": [
            {{"level_label": "", "title": "Introduction", "description": "...", "sections": null}},
            {{"level_label": "Chapitre 1", "title": "Titre", "description": "...", "sections": [
              {{"level_label": "1", "title": "Sous-titre", "description": "...", "sections": null}},
              {{"level_label": "2", "title": "Sous-titre", "description": "...", "sections": null}}
            ]}},
            {{"level_label": "", "title": "Conclusion", "description": "...", "sections": null}}
          ]
        }}


        Each section must have:
        - level_label: the numbering marker ("Chapitre 1", "1", "a", or "" for Introduction/Conclusion)
        - title: the section title WITHOUT the number
        - description: a brief description of what the section should contain
        - sections: nested sub-sections array, or null if leaf section
        """

        prompt_plan = ChatPromptTemplate.from_messages([
            ("system", system_prompt_plan),
            ("human", "Topic: {text}\nPlan instructions: {plan}")
        ])

        chain_plan = prompt_plan | structured_llm_plan

        print("=== GENERATION DU PLAN ===\n")
        plan_result = chain_plan.invoke({"text": text, "plan": plan})

        plan_generation_result = plan_result.model_dump()
        # print('plan_generation_result:\n', plan_generation_result)
        print('plan_generation_result:\n', json.dumps(plan_generation_result , indent = 2, ensure_ascii=False))
        return Response({"plan": plan_generation_result["sections"]}, status=status.HTTP_200_OK)


# class PlanGenerationView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         print(request.data)
#         text = request.data.get("text")
#         plan = request.data.get("plan")

#         from langchain_google_genai import ChatGoogleGenerativeAI
#         from langchain_core.prompts import ChatPromptTemplate
#         from pydantic import BaseModel, Field
#         from typing import List
#         import os
#         from dotenv import load_dotenv

#         load_dotenv()
#         os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

#         class SubSubSection(BaseModel):
#             """Sous-sous-section (niveau a, b, c)."""
#             level_label: str = Field(description="Label: 'a', 'b', 'c'...")
#             title: str = Field(description="Titre de la sous-sous-section")
#             description: str = Field(description="Description brève du contenu")
#         class SubSection(BaseModel):
#             """Sous-section (niveau 1, 2, 3)."""
#             level_label: str = Field(description="Label: '1', '2', '3'...")
#             title: str = Field(description="Titre de la sous-section")
#             description: str = Field(description="Description brève du contenu")
#             sections: Optional[List[SubSubSection]] = Field(default=None, description="Sous-sous-sections")
#         class Chapter(BaseModel):
#             """Chapitre du cours."""
#             level_label: str = Field(description="Label: 'Chapitre 1', 'Chapitre 2'... ou '' pour Introduction/Conclusion")
#             title: str = Field(description="Titre du chapitre")
#             description: str = Field(description="Description brève du contenu")
#             sections: Optional[List[SubSection]] = Field(default=None, description="Sous-sections du chapitre")
#         class CoursePlan(BaseModel):
#             """Plan structuré du cours."""
#             sections: List[Chapter] = Field(description="Liste ordonnée: Introduction, Chapitre 1, Chapitre 2, ..., Conclusion")
#         # ============================================
#         # CHAIN 1 : Génération du Plan
#         # ============================================
#         llm = ChatGoogleGenerativeAI(
#             # model="gemini-1.5-pro",
#             model="gemini-3-flash-preview",
#             # model="gemini-2.0-flash",
#             temperature=0,
#             max_tokens=None,
#             timeout=None,
#             max_retries=2,
#             # other params...
#         )
#         structured_llm_plan = llm.with_structured_output(CoursePlan)
#         system_prompt_plan = """
#         You generate a structured course plan (table of contents) based on the user's topic and optional plan instructions.

#         IMPORTANT: The output MUST be nested, NOT flat. Sub-sections go INSIDE their parent's "sections" field.

#         Structure:
#            - Top level sections array contains ONLY: Introduction, Chapitre 1, Chapitre 2, ..., Conclusion
#            - Each Chapitre has its sub-sections nested inside its "sections" field with level_label "1", "2", "3"...
#            - Each sub-section can have further nested sub-sub-sections with level_label "a", "b", "c"...
#            - Leaf sections (no children) must have sections: null

#         Example structure:
#         {{
#            "sections": [
#               {{"level_label": "", "title": "Introduction", "description": "...", "sections": null}},
#               {{"level_label": "Chapitre 1", "title": "Titre", "description": "...", "sections": [
#               {{"level_label": "1", "title": "Sous-titre", "description": "...", "sections": null}},
#               {{"level_label": "2", "title": "Sous-titre", "description": "...", "sections": null}}
#         ]}},
#         {{"level_label": "", "title": "Conclusion", "description": "...", "sections": null}}
#         ]
#         }}


#         Each section must have:
#             - level_label: the numbering marker ("Chapitre 1", "1", "a", or "" for Introduction/Conclusion)
#             - title: the section title WITHOUT the number
#             - description: a brief description of what the section should contain
#             - sections: nested sub-sections array, or null if leaf section
#         """
#         prompt_plan = ChatPromptTemplate.from_messages([
#             ("system", system_prompt_plan),
#             ("human", "Topic: {text}\nPlan instructions: {plan}")
#         ])
#         chain_plan = prompt_plan | structured_llm_plan
#         # ============================================
#         # INPUTS
#         # ============================================
#         text = "Générer un cours sur les Large Language Models et leur utilisation avec Pydantic et LangChain"
#         plan = "Introduction, 2 chapitres principaux, conclusion. Chaque chapitre avec 2 sous-sections."


#         # Step 1 : Générer le plan
#         print("=== GENERATION DU PLAN ===\n")
#         plan_result = chain_plan.invoke({"text": text, "plan": plan})
#         print(plan_result.model_dump_json(indent = 2))
#         return Response({"result": plan_result}, status=status.HTTP_200_OK)
#
# class CourseContentGenerationView(APIView):
#     permission_classes = [IsAuthenticated]
#
#     def post(self, request):
#         print(request.data)
#
#         sections = request.data.get("plan")
#         print('sections:\n', json.dumps(sections , indent = 2, ensure_ascii=False))
#
#         # time.sleep(10)
#
#         course_content_generation_result = """## Introduction
#
# Les Large Language Models (LLM), tels que GPT-4 ou Claude, ont révolutionné le traitement du langage naturel en permettant une compréhension et une génération de texte d'une fluidité sans précédent. Cependant, dans un contexte de développement logiciel et d'ingénierie des systèmes, la simple génération de texte libre ne suffit pas. Pour que ces modèles puissent s'intégrer efficacement dans des pipelines automatisés, il est impératif de transformer leurs sorties en données structurées. La structuration des données, souvent via des formats comme JSON ou XML, constitue le pont indispensable entre l'intelligence artificielle générative et les systèmes informatiques traditionnels. Cette interopérabilité logicielle permet non seulement une manipulation programmatique fiable des résultats, mais garantit également la cohérence des échanges entre différents services et API. Sans une structure rigoureuse, les hallucinations potentielles ou les variations syntaxiques des LLM rendraient l'automatisation fragile et difficilement scalable. Cette introduction pose les bases de la maîtrise des schémas de données pour exploiter pleinement le potentiel des LLM dans des architectures logicielles modernes.
#
# ## Chapitre 1 Fondamentaux des LLM et de Pydantic
#
# Les Large Language Models (LLM) sont intrinsèquement conçus pour générer du texte de manière probabiliste, ce qui leur confère une grande fluidité mais pose un défi technique majeur : l'imprévisibilité des sorties. En informatique, l'intégration de systèmes repose sur des contrats de données stricts, or un LLM peut produire des résultats dont la structure varie d'une exécution à l'autre, incluant parfois du texte explicatif non sollicité ou des formats JSON mal formés. Cette problématique des sorties non structurées rend complexe l'automatisation et le traitement programmatique des informations extraites. Pour pallier cela, Pydantic s'impose comme l'outil de référence dans l'écosystème Python. Pydantic est une bibliothèque de validation de données qui utilise les annotations de type pour garantir la conformité des données. En définissant des classes héritant de BaseModel, les développeurs peuvent spécifier précisément la forme attendue des données (types, contraintes de valeurs, champs obligatoires). L'introduction de Pydantic dans le flux de travail des LLM permet de forcer le modèle à respecter un schéma précis, de valider instantanément la réponse obtenue et de convertir le texte brut en objets Python manipulables de manière sécurisée, assurant ainsi la robustesse des applications basées sur l'intelligence artificielle.
#
# ### 1 Le défi de l'imprévisibilité des sorties LLM
#
# L'un des obstacles majeurs à l'intégration des modèles de langage (LLM) dans des architectures logicielles de production réside dans leur nature intrinsèquement probabiliste. Contrairement aux fonctions informatiques traditionnelles qui sont déterministes, un LLM peut produire des variations significatives dans ses réponses pour une même instruction. Cette imprévisibilité pose un défi critique lorsque la sortie doit être traitée par un autre système informatique. Le langage naturel, bien que riche et flexible pour l'interaction humaine, est structurellement ambigu. Un système automatisé ne peut pas interpréter de manière fiable des nuances sémantiques ou des changements de formatage imprévus, tels que l'ajout de texte explicatif autour d'une donnée ou une modification de la casse. Pour qu'un LLM devienne un composant logiciel fiable, il est impératif de contraindre sa sortie à des schémas de données stricts, comme le format JSON. L'utilisation de schémas permet de définir contractuellement la structure, le type et les contraintes des données attendues, transformant ainsi une réponse textuelle floue en un objet structuré exploitable par des algorithmes de validation et de traitement automatique. Sans cette rigueur, le risque d'erreurs de parsing et de comportements imprévus en aval rend l'automatisation à grande échelle quasiment impossible.
#
# ### 2 Pydantic pour la structuration de données
#
# Pydantic est une bibliothèque essentielle pour la validation de données en Python, s'appuyant sur les annotations de type pour garantir l'intégrité des structures. Pour définir un modèle, on utilise la classe 'BaseModel'. Chaque champ du modèle est déclaré avec un type spécifique, ce qui permet à Pydantic d'effectuer une validation automatique lors de la création de l'objet. Par exemple, si un champ est défini comme un entier mais reçoit une chaîne de caractères convertible, Pydantic effectuera la conversion (coercition de type) ou lèvera une erreur détaillée en cas d'incompatibilité. La conversion de données JSON en objets Python est simplifiée grâce à la méthode 'model_validate_json()', transformant une chaîne brute en une instance de classe structurée. Inversement, la méthode 'model_dump()' permet de transformer l'objet en dictionnaire, et 'model_dump_json()' en chaîne JSON. Cette approche remplace avantageusement les dictionnaires non typés, offrant une meilleure autocomplétion dans les IDE et une réduction significative des bugs liés aux données mal formées dans les applications modernes comme FastAPI.
#
# ## Chapitre 2 Intégration et Orchestration avec LangChain
#
# L'intégration de LangChain avec Pydantic constitue le socle de la création d'applications LLM fiables et typées. Cette orchestration permet de transformer les réponses textuelles brutes en objets de données structurés exploitables par une logique métier. Le composant central de cette architecture est le PydanticOutputParser. Son fonctionnement repose sur un cycle en trois étapes : d'abord, il génère des instructions de formatage spécifiques basées sur le schéma Pydantic fourni, lesquelles sont injectées dans le prompt via un PromptTemplate. Ensuite, le modèle de langage produit une sortie, généralement au format JSON, en suivant ces directives. Enfin, le parseur intercepte cette sortie et instancie le modèle Pydantic, validant au passage la conformité des types et la présence des champs requis. Pour les modèles supportant nativement l'appel de fonctions (Function Calling), LangChain propose l'interface simplifiée .with_structured_output(), qui lie directement le schéma Pydantic au modèle. Cette méthode optimise la précision du formatage en exploitant les capacités de décodage structurel du LLM, réduisant ainsi les erreurs de parsing courantes. En cas d'échec de validation, LangChain permet de mettre en place des mécanismes de correction automatique (OutputFixingParser) qui renvoient l'erreur au modèle pour qu'il rectifie sa propre sortie, assurant ainsi une robustesse accrue des pipelines d'orchestration.
#
# ### 1 Architecture de LangChain et gestion des Prompts
#
# L'architecture de LangChain repose sur une approche modulaire où les Prompts constituent le point d'entrée fondamental de l'interaction avec les modèles de langage (LLM). Un Prompt Template est une manière reproductible de générer une instruction pour le modèle, permettant d'insérer des variables dynamiques dans un texte statique. Contrairement à une simple concaténation de chaînes de caractères, les templates de LangChain offrent une abstraction pour gérer la logique de formatage. On distingue principalement deux types : le PromptTemplate classique pour les modèles de complétion et le ChatPromptTemplate pour les modèles de discussion. Ce dernier structure les échanges en rôles distincts : SystemMessage pour définir le comportement global, HumanMessage pour l'entrée utilisateur, et AIMessage pour les réponses précédentes. Pour guider le LLM vers un format spécifique, on utilise des techniques de Few-Shot Prompting, consistant à inclure des exemples de couples entrée/sortie dans le template, ou des instructions de formatage explicites couplées à des Output Parsers. Cette structuration garantit que le modèle produit des résultats prévisibles, facilitant ainsi l'intégration des réponses dans des systèmes informatiques automatisés.
#
# ### 2 Utilisation des Output Parsers Pydantic
#
# L'utilisation des PydanticOutputParser constitue l'approche la plus rigoureuse pour transformer les reponses textuelles des modeles de langage en objets de donnees structures et types. Cette methode repose sur la bibliotheque Pydantic, qui permet de definir des schemas de donnees via des classes Python. Le processus commence par la creation d'un modele heritant de 'pydantic.BaseModel', ou chaque attribut est defini avec un type precis et, si necessaire, des contraintes de validation. Une fois le modele etabli, on instancie le 'PydanticOutputParser' en lui passant ce modele en parametre. L'etape cruciale consiste a utiliser la methode 'get_format_instructions()' du parser pour recuperer les directives de formatage specifiques que le LLM doit suivre. Ces instructions sont injectees directement dans le prompt systeme ou utilisateur. Lors de l'execution, le LLM genere une chaine JSON que le parser traite ensuite via sa methode 'parse()'. Si le contenu genere par le LLM ne respecte pas le schema (champs manquants, types incorrects), Pydantic leve une exception de validation, ce qui permet de securiser l'application contre les donnees malformees. Cette technique est indispensable pour les workflows automatises ou les resultats de l'IA doivent alimenter des bases de donnees ou des API externes sans intervention humaine.
#
# ## Conclusion
#
# L'adoption d'une approche typée dans le développement d'applications basées sur l'intelligence artificielle marque une transition cruciale vers une ingénierie logicielle plus rigoureuse et prévisible. En imposant des structures de données strictes via des outils comme Pydantic ou TypeScript, les développeurs transforment les sorties probabilistes et souvent imprévisibles des modèles de langage (LLM) en objets de données exploitables et sécurisés. Cette approche offre trois avantages fondamentaux : une fiabilité accrue grâce à la validation automatique des schémas, une maintenabilité simplifiée par des contrats d'interface clairs, et une réduction drastique des erreurs d'exécution lors de l'intégration des LLM dans des systèmes complexes. Au-delà de la simple manipulation de données, le typage devient le socle de l'émergence des agents autonomes. Pour que ces agents puissent interagir de manière fiable avec leur environnement, l'utilisation de 'Function Calling' typé est indispensable, permettant de garantir que les outils externes reçoivent des paramètres valides. Les perspectives d'évolution pointent vers des systèmes d'orchestration où le type ne définit plus seulement la donnée, mais aussi les capacités et les limites éthiques de l'agent. À mesure que nous progressons vers des architectures multi-agents, la standardisation des échanges par le typage sera le garant de la sécurité et de l'alignement de ces systèmes intelligents avec les intentions humaines."""
#         # print('course_content_generation_result:\n', course_content_generation_result)
#         return Response({"result": course_content_generation_result}, status=status.HTTP_200_OK)


class CourseContentGenerationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        print(request.data)

        sections = request.data.get("plan")
        print('sections:\n', json.dumps(sections , indent = 2, ensure_ascii=False))

        # ============================================
        # SCHEMAS
        # ============================================

        class SectionContent(BaseModel):
            """Contenu généré pour une section."""
            content: str = Field(description="Le contenu détaillé de cette section du cours")

        # ============================================
        # CHAIN 2 : Génération du Contenu par section
        # ============================================

        structured_llm_content = llm.with_structured_output(SectionContent)

        system_prompt_content = """
        You generate the detailed content for ONE section of a university course.
        Write only the content for the given section title and description.
        Do not include content from other sections.
        """

        prompt_content = ChatPromptTemplate.from_messages([
            ("system", system_prompt_content),
            ("human", "Section title: {title}\nSection description: {description}")
        ])

        chain_content = prompt_content | structured_llm_content

        # Step 2 : Générer le contenu section par section
        print("\n=== GENERATION DU CONTENU ===\n")

        def generate_sections(sections):
            if not sections:
                return None
            result = []
            for section in sections:
                print(f"Generating: {section['level_label']} {section['title']}...")
                section_result = chain_content.invoke({
                    "title": section['title'],
                    "description": section['description']
                })
                print(section_result.model_dump_json(indent=2))

                result.append({
                    "level_label": section['level_label'],
                    "title": section['title'],
                    "content": section_result.content,
                    "sections": generate_sections(section.get('sections'))
                })
            return result

        course_parts = generate_sections(sections)

        # Step 3 : Assembler le cours
        print("\n=== COURS COMPLET ===\n")
        full_course = ""

        def assemble_sections(sections, level=2):
            result = ""
            if not sections:
                return result
            for part in sections:
                prefix = f"{part['level_label']} " if part['level_label'] else ""
                result += f"\n\n{'#' * level} {prefix}{part['title']}\n\n{part['content']}"
                result += assemble_sections(part['sections'], level + 1)
            return result

        full_course = assemble_sections(course_parts)
        text = request.data.get("text", "")
        Course.objects.create(
            user=request.user,
            text=text,
            plan=json.dumps(sections, ensure_ascii=False),  # save plan as JSON string
            generated_course=full_course,
        )
        print(full_course)


        # print('course_content_generation_result:\n', course_content_generation_result)
        return Response({"result": full_course}, status=status.HTTP_200_OK)

# class CourseContentGenerationView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         sections = request.data.get("plan")  # le plan édité par l'user

#         from langchain_google_genai import ChatGoogleGenerativeAI
#         from langchain_core.prompts import ChatPromptTemplate
#         from pydantic import BaseModel, Field
#         import os
#         from dotenv import load_dotenv

#         load_dotenv()
#         os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

#         class SectionContent(BaseModel):
#             """Contenu généré pour une section."""
#             content: str = Field(description="Le contenu détaillé de cette section du cours")
    
#         llm = ChatGoogleGenerativeAI(
#             model="gemini-3-flash-preview",
#             temperature=0,
#             max_tokens=None,
#             timeout=None,
#             max_retries=2,
#         )

#         # ============================================
#         # CHAIN 2 : Génération du Contenu par section
#         # ============================================

#         structured_llm_content = llm.with_structured_output(SectionContent)

#         system_prompt_content = """
#         You generate the detailed content for ONE section of a university course.
#         Write only the content for the given section title and description.
#         Do not include content from other sections.
#         """
#         prompt_content = ChatPromptTemplate.from_messages([
#             ("system", system_prompt_content),
#             ("human", "Section title: {title}\nSection description: {description}")
#         ])

#         chain_content = prompt_content | structured_llm_content
#         text = "Générer un cours sur les Large Language Models et leur utilisation avec Pydantic et LangChain"
#         plan = "Introduction, 2 chapitres principaux, conclusion. Chaque chapitre avec 2 sous-sections."


#         # Step 1 : Générer le plan
#         print("=== GENERATION DU PLAN ===\n")
#         plan_result = chain_content.invoke({"text": text, "plan": plan})

#         print(plan_result.model_dump_json(indent = 2))


#         # Step 2 : Générer le contenu section par section
#         print("\n=== GENERATION DU CONTENU ===\n")
#         def generate_sections(sections):
#             if not sections:
#                 return None
#             result = []
#             for section in sections:
#                 print(f"Generating: {section.level_label} {section.title}...")
#                 section_result = chain_content.invoke({
#                     "title": section.title,
#                     "description": section.description
#                 })
#                 print(section_result.model_dump_json(indent=2))
#                 result.append({
#                     "level_label": section.level_label,
#                     "title": section.title,
#                     "content": section_result.content,
#                     "sections": generate_sections(section.sections)
#                 })
#             return result    
        
#         course_parts = generate_sections(plan_result.sections)
#         # Step 3 : Assembler le cours
#         print("\n=== COURS COMPLET ===\n")
#         full_course = ""
#         def assemble_sections(sections, level=2):
#             result = ""
#             if not sections:
#                  return result
#             for part in sections:
#                 prefix = f"{part['level_label']} " if part['level_label'] else ""
#                 result += f"\n\n{'#' * level} {prefix}{part['title']}\n\n{part['content']}"
#                 result += assemble_sections(part['sections'], level + 1)
#             return result
#         full_course = assemble_sections(course_parts)
#         print(full_course)
# class ExamGenerationView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         text = request.data.get("prompt")
#         chapitre = request.data.get("chapitre")
#         matiere = request.data.get("matiere")
#         classe = request.data.get("classe")
#         duree = request.data.get("duree")
#         nombre_exercices = request.data.get("nombre_exercices")
#         bareme = request.data.get("bareme")
#         type_epreuve = request.data.get("type_epreuve")
#         documents_autorises = request.data.get("documents_autorises", False)

#         from langchain_google_genai import ChatGoogleGenerativeAI
#         from langchain_core.prompts import ChatPromptTemplate
#         from pydantic import BaseModel, Field
#         from typing import List
#         import os
#         from dotenv import load_dotenv

#         load_dotenv()
#         os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

#         # --- Schema structuré ---
#         class SubQuestion(BaseModel):
#             """Une sous-question d'un exercice."""
#             numero: str = Field(description="Numéro de la sous-question (ex: '1', '2-a')")
#             enonce: str = Field(description="Énoncé de la sous-question")
#             points: float = Field(description="Points attribués à cette sous-question")

#         class Exercice(BaseModel):
#             """Un exercice de l'examen."""
#             numero: int = Field(description="Numéro de l'exercice")
#             titre: str = Field(description="Titre ou thème de l'exercice", default="")
#             points_total: float = Field(description="Total des points de l'exercice")
#             sous_questions: List[SubQuestion] = Field(description="Liste des sous-questions")

#         class ExamGeneration(BaseModel):
#             """Schema structuré pour un examen universitaire."""
#             institution: str = Field(description="Nom de l'institution")
#             type_epreuve: str = Field(description="Type d'épreuve")
#             enseignant: str = Field(description="Nom de l'enseignant(e)")
#             matiere: str = Field(description="Matière")
#             annee_universitaire: str = Field(description="Année universitaire")
#             semestre: str = Field(description="Semestre")
#             classe: str = Field(description="Classe")
#             documents_autorises: str = Field(description="Autorisés ou Non autorisés")
#             duree: str = Field(description="Durée de l'examen")
#             nombre_pages: int = Field(description="Nombre de pages estimé")
#             exercices: List[Exercice] = Field(description="Liste des exercices")

#         # --- LLM ---
#         llm = ChatGoogleGenerativeAI(
#             model="gemini-3-flash-preview",
#             temperature=0,
#             max_tokens=None,
#             timeout=None,
#             max_retries=2,
#         )

#         structured_llm = llm.with_structured_output(ExamGeneration)

#         # --- Prompt ---
#         system_prompt = """
# Tu es un générateur d'examens universitaires structurés.

# Règles :
# - Génère un examen en français, bien structuré avec un en-tête et des exercices
# - Chaque exercice a des sous-questions avec des points individuels
# - La somme des points de tous les exercices DOIT être égale au barème total
# - La somme des points des sous-questions DOIT être égale au total de l'exercice
# - Répartis les points de manière cohérente selon la difficulté

# Garde-fous :
# - Si le contenu du chapitre est vide ou absent : mets institution="ERREUR" et un seul exercice avec enonce="Veuillez fournir le contenu du chapitre"
# - Si les instructions ne concernent pas la génération d'examen : mets institution="ERREUR" et un seul exercice avec enonce="Veuillez demander une génération d'examen"
# - Si le chapitre n'est pas éducatif : mets institution="ERREUR" et un seul exercice avec enonce="Le chapitre fourni n'est pas éducatif"
# """

#         prompt = ChatPromptTemplate.from_messages([
#             ("system", system_prompt),
#             ("human", """
# Instructions de l'enseignant : {text}

# Contenu du chapitre : {chapter}

# Métadonnées de l'examen :
# - Matière : {matiere}
# - Classe : {classe}
# - Durée : {duree}
# - Nombre d'exercices : {nombre_exercices}
# - Barème total : {bareme}
# - Type d'épreuve : {type_epreuve}
# - Documents autorisés : {documents_autorises}
# """)
#         ])

#         chain = prompt | structured_llm

#         result = chain.invoke({
#             "text": text,
#             "chapter": chapitre,
#             "matiere": matiere,
#             "classe": classe,
#             "duree": duree,
#             "nombre_exercices": nombre_exercices,
#             "bareme": bareme,
#             "type_epreuve": type_epreuve,
#             "documents_autorises": "Oui" if documents_autorises else "Non",
#         })

#         # --- Construire le résultat structuré ---
#         exam_data = {
#             "institution": result.institution,
#             "type_epreuve": result.type_epreuve,
#             "enseignant": result.enseignant,
#             "matiere": result.matiere,
#             "annee_universitaire": result.annee_universitaire,
#             "semestre": result.semestre,
#             "classe": result.classe,
#             "documents_autorises": result.documents_autorises,
#             "duree": result.duree,
#             "nombre_pages": result.nombre_pages,
#             "exercices": [
#                 {
#                     "numero": ex.numero,
#                     "titre": ex.titre,
#                     "points_total": ex.points_total,
#                     "sous_questions": [
#                         {
#                             "numero": sq.numero,
#                             "enonce": sq.enonce,
#                             "points": sq.points,
#                         }
#                         for sq in ex.sous_questions
#                     ],
#                 }
#                 for ex in result.exercices
#             ],
#         }

#         Exam.objects.create(
#             user=request.user,
#             prompt=text,
#             chapitre=chapitre,
#             matiere=matiere,
#             classe=classe,
#             duree=duree,
#             nombre_exercices=nombre_exercices,
#             bareme=bareme,
#             type_epreuve=type_epreuve,
#             documents_autorises=documents_autorises,
#             generated_exam=str(exam_data),
#         )

#         return Response({"result": exam_data}, status=status.HTTP_200_OK)

# import json
# class ExamGenerationView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         print(request.data)

#         text = request.data.get("prompt")
#         print('text:\n', text)
#         chapitre = request.data.get("chapitre")
#         print('chapitre:\n', chapitre)
#         matiere = request.data.get("matiere")
#         classe = request.data.get("classe")
#         duree = request.data.get("duree")
#         nombre_exercices = request.data.get("nombre_exercices")
#         bareme = request.data.get("bareme")
#         type_epreuve = request.data.get("type_epreuve")
#         documents_autorises = request.data.get("documents_autorises", False)

#         exam_generation_result = {
#             'institution': 'Université de Technologie',
#             'type_epreuve': 'Examen (Session Principale)',
#             'enseignant': 'Dr. Jean Dupont',
#             'matiere': 'Intelligence Artificielle',
#             'annee_universitaire': '2024-2025',
#             'semestre': '1',
#             'classe': 'MRSIM 1 A',
#             'documents_autorises': 'Non autorisés',
#             'duree': '1h30',
#             'nombre_pages': 2,
#             'exercices': [
#                 {
#                     'numero': 1,
#                     'titre': 'Algorithmes de Recherche et Élagage',
#                     'enonce_exercice': "Cet exercice porte sur les techniques de recherche dans les arbres de jeux et l'optimisation des parcours.",
#                     'points_total': 7.0,
#                     'sous_questions': [
#                         {
#                             'numero': '1',
#                             'enonce': "Expliquez le principe de fonctionnement de l'algorithme Minimax dans le cadre d'un jeu à deux joueurs à somme nulle.",
#                             'points': 2.0,
#                         },
#                         {
#                             'numero': '2',
#                             'enonce': "Décrivez le mécanisme de l'élagage Alpha-Bêta et précisez comment il permet de réduire le nombre de nœuds explorés sans modifier la décision finale.",
#                             'points': 2.0,
#                         },
#                         {
#                             'numero': '3',
#                             'enonce': "Considérons un arbre de jeu de profondeur 2. Si les feuilles ont pour valeurs (3, 12, 8, 2, 4, 6, 14, 5, 2), déterminez la valeur de la racine en utilisant l'élagage Alpha-Bêta (ordre de gauche à droite).",
#                             'points': 3.0,
#                         },
#                     ],
#                 },
#                 {
#                     'numero': 2,
#                     'titre': 'Logique Propositionnelle et des Prédicats',
#                     'enonce_exercice': 'Cet exercice évalue la capacité à formaliser des connaissances et à manipuler les règles de la logique formelle.',
#                     'points_total': 7.0,
#                     'sous_questions': [
#                         {
#                             'numero': '1',
#                             'enonce': "Traduisez la phrase suivante en logique des prédicats du premier ordre : 'Tout étudiant qui étudie l'IA aime les algorithmes.'",
#                             'points': 2.0,
#                         },
#                         {
#                             'numero': '2',
#                             'enonce': "Détaillez la procédure de mise sous Forme Clausale (CNF) d'une formule logique complexe.",
#                             'points': 3.0,
#                         },
#                         {
#                             'numero': '3',
#                             'enonce': 'Énoncez le principe de la résolution et expliquez pourquoi il est fondamental pour la démonstration automatique de théorèmes.',
#                             'points': 2.0,
#                         },
#                     ],
#                 },
#                 {
#                     'numero': 3,
#                     'titre': 'Théorie des Jeux Combinatoires',
#                     'enonce_exercice': "Cet exercice traite des concepts fondamentaux de l'interaction stratégique entre agents.",
#                     'points_total': 6.0,
#                     'sous_questions': [
#                         {
#                             'numero': '1',
#                             'enonce': "Définissez ce qu'est un jeu à information parfaite et donnez deux exemples concrets.",
#                             'points': 2.0,
#                         },
#                         {
#                             'numero': '2',
#                             'enonce': "Expliquez la notion d'équilibre de Nash dans le contexte d'un jeu non-coopératif.",
#                             'points': 2.0,
#                         },
#                         {
#                             'numero': '3',
#                             'enonce': 'Quelle est la différence majeure entre un jeu fini et un jeu infini en théorie des jeux combinatoires ?',
#                             'points': 2.0,
#                         },
#                     ],
#                 },
#             ],
#         }
        
        
        
#         Exam.objects.create(
#             user=request.user,
#             prompt=text,
#             chapitre=chapitre,
#             matiere=matiere,
#             classe=classe,
#             duree=duree,
#             nombre_exercices=nombre_exercices,
#             bareme=bareme,
#             type_epreuve=type_epreuve,
#             documents_autorises=documents_autorises,
#             generated_exam=json.dumps(exam_generation_result, ensure_ascii=False),
#         )
           
#         # print(exam_generation_result.model_dump_json(indent=2))
#         print(json.dumps(exam_generation_result,indent=2))
#         return Response({"result": exam_generation_result}, status=status.HTTP_200_OK)

        
    

    


# class ExamGenerationView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         text = request.data.get("prompt")
#         chapitre = request.data.get("chapitre")
#         matiere = request.data.get("matiere")
#         classe = request.data.get("classe")
#         duree = request.data.get("duree")
#         nombre_exercices = request.data.get("nombre_exercices")
#         bareme = request.data.get("bareme")
#         type_epreuve = request.data.get("type_epreuve")
#         documents_autorises = request.data.get("documents_autorises", False)

#         from langchain_google_genai import ChatGoogleGenerativeAI
#         from langchain_core.prompts import ChatPromptTemplate
#         from pydantic import BaseModel, Field
#         import os
#         from dotenv import load_dotenv

#         load_dotenv()
#         os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

#         class ExamGeneration(BaseModel):
#             """Schema for generated Exam."""
#             exam: str = Field(description="Exam.")

        # llm = ChatGoogleGenerativeAI(
        #     model="gemini-3-flash-preview",
        #     temperature=0,
        #     max_tokens=None,
        #     timeout=None,
        #     max_retries=2,
        # )

#         structured_llm = llm.with_structured_output(ExamGeneration)

#         system_prompt = """
#         You generate a structured university exam based on teacher instructions, course chapter, and exam metadata.

#         The exam must follow this format:
#         - Header: institution name, exam type, teacher, subject, academic year, semester, class, documents allowed/not allowed, date, duration, number of pages
#         - Body: exercises with point values as specified by the total score distribution across the number of exercises
#         - Each exercise must have sub-questions with individual point values
#         - The total of all exercise points must equal the total score (barème)

#         Generate the exam in French.
#         """

#         prompt = ChatPromptTemplate.from_messages([
#             ("system", system_prompt),
#             ("human", """
# Instructions de l'enseignant : {text}

# Contenu du chapitre : {chapter}

# Métadonnées de l'examen :
# - Matière : {matiere}
# - Classe : {classe}
# - Durée : {duree}
# - Nombre d'exercices : {nombre_exercices}
# - Barème total : {bareme}
# - Type d'épreuve : {type_epreuve}
# - Documents autorisés : {documents_autorises}
# """)
#         ])

#         chain = prompt | structured_llm

#         result = chain.invoke({
#             "text": text,
#             "chapter": chapitre,
#             "matiere": matiere,
#             "classe": classe,
#             "duree": duree,
#             "nombre_exercices": nombre_exercices,
#             "bareme": bareme,
#             "type_epreuve": type_epreuve,
#             "documents_autorises": "Oui" if documents_autorises else "Non",
#         })

#         exam_result = result.exam

#         Exam.objects.create(
#             user=request.user,
#             prompt=text,
#             chapitre=chapitre,
#             matiere=matiere,
#             classe=classe,
#             duree=duree,
#             nombre_exercices=nombre_exercices,
#             bareme=bareme,
#             type_epreuve=type_epreuve,
#             documents_autorises=documents_autorises,
#             generated_exam=exam_result,
#         )

#         return Response({"result": exam_result}, status=status.HTTP_200_OK)




class SousQuestion(BaseModel):
    numero: str = Field(description="Numéro de la sous-question")
    enonce: str = Field(description="Énoncé de la sous-question")
    points: float = Field(description="Points attribués à cette sous-question")


class Exercice(BaseModel):
    numero: int = Field(description="Numéro de l'exercice")
    titre: str = Field(description="Titre de l'exercice")
    enonce_exercice: str = Field(description="Énoncé général de l'exercice")
    points_total: float = Field(description="Total des points de l'exercice")
    sous_questions: List[SousQuestion] = Field(description="Liste des sous-questions")


class ExamGeneration(BaseModel):
    """Schema for a structured university exam."""
    institution: str = Field(description="Nom de l'institution")
    type_epreuve: str = Field(description="Type d'épreuve")
    enseignant: str = Field(description="Nom de l'enseignant")
    matiere: str = Field(description="Matière de l'examen")
    annee_universitaire: str = Field(description="Année universitaire")
    semestre: str = Field(description="Semestre")
    classe: str = Field(description="Classe")
    documents_autorises: str = Field(description="Documents autorisés ou non")
    duree: str = Field(description="Durée de l'examen")
    nombre_pages: int = Field(description="Nombre de pages estimé")
    exercices: List[Exercice] = Field(description="Liste des exercices")


class ExamGenerationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        text = request.data.get("prompt")
        chapitre = request.data.get("chapitre")
        matiere = request.data.get("matiere")
        classe = request.data.get("classe")
        duree = request.data.get("duree")
        nombre_exercices = request.data.get("nombre_exercices")
        bareme = request.data.get("bareme")
        type_epreuve = request.data.get("type_epreuve")
        documents_autorises = request.data.get("documents_autorises", False)

        llm = ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
        )

        structured_llm = llm.with_structured_output(ExamGeneration)

        system_prompt = """
        You generate a structured university exam based on teacher instructions, course chapter, and exam metadata.

        The exam must follow this format:
        - Header: institution name, exam type, teacher, subject, academic year, semester, class, documents allowed/not allowed, date, duration, number of pages
        - Body: exercises with point values as specified by the total score distribution across the number of exercises
        - Each exercise must have sub-questions with individual point values
        - The total of all exercise points must equal the total score (barème)

        Generate the exam in French.
        """

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", """
Instructions de l'enseignant : {text}
Contenu du chapitre : {chapter}
Métadonnées de l'examen :
- Matière : {matiere}
- Classe : {classe}
- Durée : {duree}
- Nombre d'exercices : {nombre_exercices}
- Barème total : {bareme}
- Type d'épreuve : {type_epreuve}
- Documents autorisés : {documents_autorises}
""")
        ])

        chain = prompt | structured_llm

        result = chain.invoke({
            "text": text,
            "chapter": chapitre,
            "matiere": matiere,
            "classe": classe,
            "duree": duree,
            "nombre_exercices": nombre_exercices,
            "bareme": bareme,
            "type_epreuve": type_epreuve,
            "documents_autorises": "Oui" if documents_autorises else "Non",
        })

        exam_data = result.model_dump()

        Exam.objects.create(
            user=request.user,
            prompt=text,
            chapitre=chapitre,
            matiere=matiere,
            classe=classe,
            duree=duree,
            nombre_exercices=nombre_exercices,
            bareme=bareme,
            type_epreuve=type_epreuve,
            documents_autorises=documents_autorises,
            generated_exam=json.dumps(exam_data, ensure_ascii=False),
        )

        return Response({"result": exam_data}, status=status.HTTP_200_OK)


# class ExamEvaluationView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         print(request.data)

#         exam_reference = request.data.get("exam_reference")
#         print('exam_reference:\n', exam_reference)
#         copie_etudiant = request.data.get("copie_etudiant")
#         print('copie_etudiant:\n', copie_etudiant)
#         matiere = request.data.get("matiere")
#         bareme = request.data.get("bareme")

#         evaluation_result = {
#             'nom_etudiant': 'Ahmed Ben Ali',
#             'matiere': 'Intelligence Artificielle',
#             'exercices': [
#                 {
#                     'numero': 1,
#                     'titre': 'Algorithmes de recherche',
#                     'sous_questions': [
#                         {
#                             'numero': '1',
#                             'reponse_etudiant': "Minimax est un algorithme pour les jeux. Il y a deux joueurs, un qui maximise et un qui minimise. L'algorithme parcourt l'arbre de jeu.",
#                             'reponse_correcte': "Minimax est un algorithme de décision utilisé dans les jeux à deux joueurs. Il explore l'arbre de jeu en alternant entre maximisation (joueur MAX) et minimisation (joueur MIN). L'algorithme parcourt l'arbre jusqu'aux feuilles et remonte les valeurs.",
#                             'est_correct': False,
#                             'points_obtenus': 2.0,
#                             'points_max': 3.0,
#                             'commentaire': "La définition est correcte mais il manque l'explication sur la remontée des valeurs et l'objectif précis de MAX et MIN.",
#                         },
#                         {
#                             'numero': '2',
#                             'reponse_etudiant': "Alpha-beta est plus rapide que Minimax car il coupe des branches inutiles.",
#                             'reponse_correcte': "L'élagage alpha-beta réduit le nombre de noeuds évalués sans changer le résultat. Il élimine les branches qui ne peuvent pas influencer la décision finale. Dans le meilleur cas, il réduit la complexité de O(b^d) à O(b^(d/2)).",
#                             'est_correct': False,
#                             'points_obtenus': 1.5,
#                             'points_max': 3.0,
#                             'commentaire': "L'avantage principal est cité mais l'explication manque de précision technique (conservation du résultat, gain de complexité).",
#                         },
#                         {
#                             'numero': '3',
#                             'reponse_etudiant': "La complexité est O(b^d).",
#                             'reponse_correcte': "O(b^d) où b est le facteur de branchement et d la profondeur de l'arbre.",
#                             'est_correct': True,
#                             'points_obtenus': 2.0,
#                             'points_max': 2.0,
#                             'commentaire': "Réponse exacte.",
#                         },
#                     ],
#                     'points_obtenus': 5.5,
#                     'points_max': 8.0,
#                     'commentaire_exercice': "Bonne compréhension globale des algorithmes de recherche, bien que les explications manquent parfois de profondeur.",
#                 },
#                 {
#                     'numero': 2,
#                     'titre': 'Logique',
#                     'sous_questions': [
#                         {
#                             'numero': '1',
#                             'reponse_etudiant': "∀x (¬P(x) ∨ ∃y Q(x,y)) Après skolemisation : ∀x (¬P(x) ∨ Q(x, f(x))) Forme clausale : {¬P(x), Q(x, f(x))}",
#                             'reponse_correcte': "Élimination de l'implication : ∀x (¬P(x) ∨ ∃y Q(x,y)); Skolemisation : ∀x (¬P(x) ∨ Q(x, f(x))); Forme clausale : {¬P(x), Q(x, f(x))}",
#                             'est_correct': True,
#                             'points_obtenus': 3.0,
#                             'points_max': 3.0,
#                             'commentaire': "La conversion est parfaitement exécutée avec toutes les étapes nécessaires.",
#                         },
#                         {
#                             'numero': '2',
#                             'reponse_etudiant': "On a P et P implique Q. Donc Q est vrai.",
#                             'reponse_correcte': "Clauses : {P}, {¬P, Q}; Négation de la conclusion : {¬Q}; Résolution de {P} et {¬P, Q} donne {Q}; Résolution de {Q} et {¬Q} donne la clause vide □.",
#                             'est_correct': False,
#                             'points_obtenus': 1.0,
#                             'points_max': 4.0,
#                             'commentaire': "L'étudiant a compris la logique (Modus Ponens) mais n'a pas utilisé la méthode de résolution demandée.",
#                         },
#                     ],
#                     'points_obtenus': 4.0,
#                     'points_max': 7.0,
#                     'commentaire_exercice': "La partie formelle de conversion est acquise, mais la méthode de résolution par l'absurde n'est pas appliquée.",
#                 },
#                 {
#                     'numero': 3,
#                     'titre': 'Théorie des jeux',
#                     'sous_questions': [
#                         {
#                             'numero': '1',
#                             'reponse_etudiant': "C'est un jeu à deux joueurs sans hasard.",
#                             'reponse_correcte': "Un jeu combinatoire est un jeu à deux joueurs, à information parfaite, sans hasard, où les joueurs alternent les coups et le jeu se termine en un nombre fini de coups.",
#                             'est_correct': False,
#                             'points_obtenus': 1.0,
#                             'points_max': 2.0,
#                             'commentaire': "Définition incomplète : il manque les notions d'information parfaite et de finitude du jeu.",
#                         },
#                         {
#                             'numero': '2',
#                             'reponse_etudiant': "(pas répondu)",
#                             'reponse_correcte': "Le théorème de Sprague-Grundy établit que tout jeu combinatoire impartial est équivalent à un jeu de Nim. Chaque position du jeu a une valeur de Grundy (nimber). Une position est perdante si et seulement si sa valeur de Grundy est 0.",
#                             'est_correct': False,
#                             'points_obtenus': 0.0,
#                             'points_max': 3.0,
#                             'commentaire': "Question non traitée.",
#                         },
#                     ],
#                     'points_obtenus': 1.0,
#                     'points_max': 5.0,
#                     'commentaire_exercice': "Exercice très peu traité, les bases de la théorie des jeux combinatoires ne sont pas assez développées.",
#                 },
#             ],
#             'note_finale': 10.5,
#             'bareme_total': 20.0,
#             'appreciation_generale': "Un ensemble moyen. L'étudiant possède les bases mais manque de rigueur dans l'application des méthodes formelles.",
#             'points_forts': [
#                 "Maîtrise de la conversion en forme clausale",
#                 "Connaissance de la complexité de Minimax",
#             ],
#             'points_a_ameliorer': [
#                 "Application rigoureuse de la méthode de résolution en logique",
#                 "Précision des définitions théoriques (jeux combinatoires, alpha-beta)",
#                 "Apprentissage du théorème de Sprague-Grundy",
#             ],
#         }

#         print(json.dumps(evaluation_result, indent=2, ensure_ascii=False))
#         return Response({"result": evaluation_result}, status=status.HTTP_200_OK)

class ExamEvaluationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        print(request.data)

        exam_reference = request.data.get("exam_reference")
        print('exam_reference:\n', exam_reference)
        copie_etudiant = request.data.get("copie_etudiant")
        print('copie_etudiant:\n', copie_etudiant)
        matiere = request.data.get("matiere")
        bareme = request.data.get("bareme")

        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_core.prompts import ChatPromptTemplate
        from pydantic import BaseModel, Field
        from typing import List
        import os
        from dotenv import load_dotenv

        load_dotenv()
        os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

        class CorrectionSousQuestion(BaseModel):
            numero: str = Field(description="Numéro de la sous-question (ex: '1', '2-a')")
            reponse_etudiant: str = Field(description="Résumé de la réponse de l'étudiant")
            reponse_correcte: str = Field(description="La réponse correcte de référence")
            est_correct: bool = Field(description="True si la réponse est entièrement correcte")
            points_obtenus: float = Field(description="Points obtenus par l'étudiant")
            points_max: float = Field(description="Points maximum pour cette sous-question")
            commentaire: str = Field(description="Commentaire détaillé sur la réponse (erreurs, points forts)")

        class CorrectionExercice(BaseModel):
            numero: int = Field(description="Numéro de l'exercice")
            titre: str = Field(description="Titre de l'exercice", default="")
            sous_questions: List[CorrectionSousQuestion] = Field(description="Corrections de chaque sous-question")
            points_obtenus: float = Field(description="Total des points obtenus pour cet exercice")
            points_max: float = Field(description="Total des points max pour cet exercice")
            commentaire_exercice: str = Field(description="Commentaire général sur l'exercice")

        class EvaluationExam(BaseModel):
            nom_etudiant: str = Field(description="Nom de l'étudiant (si identifiable)")
            matiere: str = Field(description="Matière de l'examen")
            exercices: List[CorrectionExercice] = Field(description="Corrections de chaque exercice")
            note_finale: float = Field(description="Note finale de l'étudiant")
            bareme_total: float = Field(description="Barème total de l'examen")
            appreciation_generale: str = Field(description="Appréciation générale de la copie")
            points_forts: List[str] = Field(description="Liste des points forts de la copie")
            points_a_ameliorer: List[str] = Field(description="Liste des points à améliorer")

        llm = ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
        )

        structured_llm = llm.with_structured_output(EvaluationExam)

        system_prompt = """
Tu es un correcteur d'examens universitaires rigoureux et juste.

Tu reçois :
1. Un examen corrigé de référence (avec les réponses correctes et le barème)
2. La copie d'un étudiant à corriger

Règles de correction :
- Compare chaque réponse de l'étudiant avec la réponse de référence
- Attribue des points partiels si la réponse est partiellement correcte
- La somme des points obtenus par exercice DOIT égaler la somme des points des sous-questions
- La note finale DOIT égaler la somme des points obtenus de tous les exercices
- Sois précis dans tes commentaires : indique ce qui est correct, ce qui manque, et les erreurs
- Si une réponse est vide ou absente, attribue 0 points
- Si la réponse est correcte mais mal formulée, accorde au moins des points partiels
- Accorde le bénéfice du doute pour les réponses équivalentes mais formulées différemment

Garde-fous :
- Si l'examen de référence est vide : mets note_finale=0 et appreciation_generale="ERREUR: Examen de référence manquant"
- Si la copie de l'étudiant est vide : mets note_finale=0 et appreciation_generale="Copie vide"
- Si le contenu n'est pas un examen : mets note_finale=0 et appreciation_generale="ERREUR: Le contenu fourni n'est pas un examen"
"""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", """
EXAMEN CORRIGÉ DE RÉFÉRENCE :
{exam_reference}

COPIE DE L'ÉTUDIANT À CORRIGER :
{copie_etudiant}

Métadonnées :
- Matière : {matiere}
- Barème total : {bareme}
""")
        ])

        chain = prompt | structured_llm

        result = chain.invoke({
            "exam_reference": exam_reference,
            "copie_etudiant": copie_etudiant,
            "matiere": matiere,
            "bareme": bareme,
        })

        evaluation_result = result.model_dump()

        ExamEvaluation.objects.create(
            user=request.user,
            exam_reference=exam_reference,
            copie_etudiant=copie_etudiant,
            matiere=matiere,
            bareme=bareme,
            generated_evaluation=json.dumps(evaluation_result, ensure_ascii=False),
        )

        print(json.dumps(evaluation_result, indent=2, ensure_ascii=False))
        return Response({"result": evaluation_result}, status=status.HTTP_200_OK)



class ChatbotView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_message = request.data.get("message", "")
        course = request.data.get("course", "")
        conversation_id = request.data.get("conversation_id", None)

        if not user_message:
            return Response({"error": "Message is required"}, status=status.HTTP_400_BAD_REQUEST)

        from .chatbot import student_chatbot, get_session

        # Récupérer ou créer la conversation
        if conversation_id:
            try:
                conversation = Conversation.objects.get(id=conversation_id, user=request.user)
                course = conversation.course_text
            except Conversation.DoesNotExist:
                return Response({"error": "Conversation not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            if not course:
                return Response({"error": "Course is required for new conversation"}, status=status.HTTP_400_BAD_REQUEST)
            conversation = Conversation.objects.create(user=request.user, course_text=course)

        

        # Appeler le chatbot
        session_id = f"conv_{conversation.id}"

        # Appeler le chatbot
        try:
            reply = student_chatbot(user_message, course, session_id)
        except Exception as e:
            print(f"❌ Erreur chatbot: {e}")
            import traceback
            traceback.print_exc()
            return Response({"response": f"Erreur: {str(e)}", "conversation_id": conversation.id}, status=status.HTTP_200_OK)

        print("\n" + "=" * 60)
        print("📨 CHATBOT VIEW")
        print(f"   Message: {user_message[:80]}")
        print(f"   Course: {'(texte)' if course else '(vide)'} - {len(course)} cars")
        print(f"   Conversation ID: {conversation_id}")
        print(f"   Session ID: {session_id}")
        print(f"   Reply: {reply[:200]}...")
        print("=" * 60)


        # Sauvegarder les messages en DB
        ChatMessage.objects.create(conversation=conversation, role='user', content=user_message)
        ChatMessage.objects.create(conversation=conversation, role='bot', content=reply)
        
        return Response({
            "response": reply,
            "conversation_id": conversation.id
        }, status=status.HTTP_200_OK)


class ChatbotUploadPdfView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        pdf_file = request.FILES.get('pdf')
        if not pdf_file:
            return Response({"error": "PDF file is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Sauvegarder le PDF temporairement
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'chat_pdfs')
        os.makedirs(upload_dir, exist_ok=True)
        pdf_path = os.path.join(upload_dir, pdf_file.name)

        with open(pdf_path, 'wb') as f:
            for chunk in pdf_file.chunks():
                f.write(chunk)

        # Créer la conversation avec le chemin PDF
        conversation = Conversation.objects.create(
            user=request.user,
            course_text=pdf_path
        )
        
        from .chatbot import student_chatbot
        session_id = f"conv_{conversation.id}"
                

        # Appeler le chatbot
        try:
            reply = student_chatbot("Cours chargé depuis un fichier PDF. Présente-toi et dis que le cours est prêt.", pdf_path, session_id)

        except Exception as e:
            print(f"❌ Erreur chatbot: {e}")
            import traceback
            traceback.print_exc()
            return Response({"response": f"Erreur: {str(e)}", "conversation_id": conversation.id}, status=status.HTTP_200_OK)

        print("\n" + "=" * 60)
        print("📄 UPLOAD PDF VIEW")
        print(f"   Fichier: {pdf_file.name}")
        print(f"   Taille: {pdf_file.size / 1024:.1f} KB")
        print(f"   Chemin sauvegardé: {pdf_path}")
        print(f"   Conversation ID: {conversation.id}")
        print(f"   Session ID: conv_{conversation.id}")
        print(f"   Reply: {reply[:200]}...")
        print("=" * 60)



        ChatMessage.objects.create(conversation=conversation, role='user', content='__LOAD_COURSE__')
        ChatMessage.objects.create(conversation=conversation, role='bot', content=reply)
        
        return Response({
            "response": reply,
            "conversation_id": conversation.id
        }, status=status.HTTP_200_OK)

class ChatHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Liste toutes les conversations de l'utilisateur"""
        conversations = Conversation.objects.filter(user=request.user).order_by('-created_at')
        serializer = ConversationSerializer(conversations, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ChatConversationView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_id):
        """Récupérer les messages d'une conversation spécifique"""
        try:
            conversation = Conversation.objects.get(id=conversation_id, user=request.user)
        except Conversation.DoesNotExist:
            return Response({"error": "Conversation not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ConversationSerializer(conversation)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ChatbotResetView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        conversation_id = request.data.get("conversation_id", None)

        if conversation_id:
            from .chatbot import reset_session
            reset_session(f"conv_{conversation_id}")

        return Response({"message": "Session réinitialisée"}, status=status.HTTP_200_OK)


class TDListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tds = TD.objects.filter(user=request.user).order_by('-created_at')
        serializer = TDSerializer(tds, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class TPListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tps = TP.objects.filter(user=request.user).order_by('-created_at')

        print(tps)
        serializer = TPSerializer(tps, many=True)
        print(serializer.data)
        return Response(serializer.data, status=status.HTTP_200_OK)

class CourseListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        courses = Course.objects.filter(user=request.user).order_by('-created_at')
        serializer = CourseSerializer(courses, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class ExamListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        exams = Exam.objects.filter(user=request.user).order_by('-created_at')
        serializer = ExamSerializer(exams, many=True)
        return Response(serializer.data)

class ExamEvaluationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        evaluations = ExamEvaluation.objects.filter(user=request.user).order_by('-created_at')
        serializer = ExamEvaluationSerializer(evaluations, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
