#!/usr/bin/env python3
"""
Unit tests for keyword_match in crawler.py
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml

from crawler import DEFAULT_KEYWORDS, is_about_member, keyword_match, keywords_for_language

KEYWORDS = DEFAULT_KEYWORDS.split(",")
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "feeds.yaml")) as _f:
    LANGUAGE_KEYWORDS = yaml.safe_load(_f).get("keywords") or {}


class TestEnclave(unittest.TestCase):

    def test_computing_enclaves_match(self):
        for text in [
            "Apple's Secure Enclave stores the keys",
            "Code runs inside an SGX enclave",
            "AWS Nitro Enclaves now support GPUs",
            "Attackers read enclave memory through a side channel",
            "New enclave technology promises better protection",
            "Enclaves isolate sensitive workloads from the host",
        ]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)

    def test_territorial_enclaves_do_not_match(self):
        for text in [
            "Social media rumors sparked migration surge from Morocco to Spain's Ceuta enclave",
            "Gaza building collapse shows dangers plaguing enclave since Israel-Hamas truce",
            "Russia's Baltic enclave of Kaliningrad",
            "Hamas's military arm said the enclave was under bombardment",
            "an affluent enclave of the city where tech workers live",
        ]:
            self.assertFalse(keyword_match(text, KEYWORDS), text)

    def test_territorial_enclave_does_not_hide_other_keywords(self):
        self.assertTrue(keyword_match(
            "Gaza enclave news. Separately, Intel shipped TDX updates.", KEYWORDS))

    def test_buick_enclave_does_not_match(self):
        self.assertFalse(keyword_match("The 2026 Buick Enclave review", KEYWORDS))


class TestAcronyms(unittest.TestCase):

    def test_acronyms_are_case_sensitive_words(self):
        self.assertTrue(keyword_match("Intel TDX and AMD SEV-SNP", KEYWORDS))
        self.assertFalse(keyword_match("The committee met several times", KEYWORDS))
        self.assertFalse(keyword_match("a golf tee", KEYWORDS))

    def test_plurals_match(self):
        for text in ["Two TEEs were compared", "Azure confidential VMs",
                     "confidential containers on Kubernetes"]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)

    def test_spelled_out_tee_and_confidential_ai_match(self):
        for text in ["runs in a trusted execution environment",
                     "Fortanix announces Confidential AI for Kubernetes"]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)

    def test_confidential_ai_data_does_not_match(self):
        for text in ["MiniMax linked to unauthorized access of confidential AI user data - report",
                     "Staff pasted confidential AI chat logs into a forum"]:
            self.assertFalse(keyword_match(text, KEYWORDS), text)
        for text in ["Confidential AI for enterprise", "confidential AI workloads on NVIDIA",
                     "confidential AI protects user data in use"]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)

    def test_confidential_ai_trade_secrets_does_not_match(self):
        for text in ["OpenAI Takes Apple to Court Over Alleged Theft of Confidential AI Technology - The420",
                     "Engineer charged with stealing confidential AI research for a rival",
                     "Leaked confidential AI roadmap shows new models",
                     "OpenAI Accuses Apple Of Obtaining Confidential AI Device Information, "
                     "Pressuring Suppliers - Forbes Middle East"]:
            self.assertFalse(keyword_match(text, KEYWORDS), text)
        for text in ["Confidential AI startup sued over patents uses Intel TDX enclaves",
                     "Fortanix launches confidential AI technology",
                     "Court ruling aside, confidential AI on confidential computing GPUs grows"]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)

    def test_confidential_ai_talks_does_not_match(self):
        self.assertFalse(keyword_match(
            "Inside Labor’s confidential AI copyright talks - The Saturday Paper", KEYWORDS))
        self.assertTrue(keyword_match(
            "Confidential AI talks at KubeCon: TEEs and attestation for GPUs", KEYWORDS))

    def test_secure_enclave_program_does_not_match(self):
        self.assertFalse(keyword_match(
            "$3.2 billion from the Secure Enclave program, which supports secure "
            "semiconductor production at Intel", KEYWORDS))
        self.assertTrue(keyword_match("Apple's Secure Enclave stores the keys", KEYWORDS))

    def test_singapore_exchange_sgx_does_not_match(self):
        self.assertFalse(keyword_match("Shares listed on SGX rose 3%", KEYWORDS))
        self.assertFalse(keyword_match(
            "Cloud and technology stocks trading on the SGX rose", KEYWORDS))
        self.assertTrue(keyword_match("Intel SGX is being retired", KEYWORDS))

    def test_bare_exchange_sgx_does_not_match(self):
        for text in [
            "SGX hunts for new CEO as Loh Boon Chye plans 2027 exit",
            "chairman Koh Boon Hwee will help pick a successor. SGX posted record "
            "revenue of US$1.17B and US$595M adjusted net profit in FY2026.",
        ]:
            self.assertFalse(keyword_match(text, KEYWORDS), text)

    def test_computing_sgx_matches(self):
        for text in [
            "Linux 7.5 drops the SGX driver",
            "Researchers break SGX with a new side-channel",
            "Code runs inside an SGX enclave",
            "SGX attestation keys leaked",
        ]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)

    def test_package_names_do_not_match(self):
        # LWN "Security updates for Friday", 2026-11-05 edition
        for text in [
            "SUSE openSUSE-SU-2026:12161-1 TW aws-nitro-enclaves-binaryblobs-upstream 2026-10-29",
            "Fedora FEDORA-2026-1234 F45 aws-nitro-enclaves-cli 2026-11-02",
        ]:
            self.assertFalse(keyword_match(text, KEYWORDS), text)

    def test_hyphenated_prose_still_matches(self):
        for text in ["AWS Nitro Enclaves now support GPUs", "Intel SGX-enabled servers",
                     "AMD SEV-SNP guests", "TEE-based key management",
                     "the Confidential Containers project"]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)

    def test_incident_severity_sev_does_not_match(self):
        for text in [
            # InfoQ panel transcript, 2026-11-04 edition
            "Given some of the things that have happened in Amazon recently where "
            "there has been agent accelerated SEVs, is there anything that we're "
            "learning about why agents can help us to make bad choices",
            "The outage was declared a SEV1 within minutes",
            "AWS cloud teams page on-call for any SEV-2 in software they own",
            "We hold a blameless review after every SEV",
        ]:
            self.assertFalse(keyword_match(text, KEYWORDS), text)

    def test_computing_sev_matches(self):
        for text in [
            "AMD SEV protects guest memory",
            "Linux 7.6 improves SEV support in KVM",
            "SEV-encrypted VMs on EPYC",
            "a new attack on SEV guests",
            "AMD SEV-SNP lands in QEMU",
            "SEV-ES support for older processors",
        ]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)

    def test_telephone_exchange_tdx_does_not_match(self):
        for text in [
            # Bloter, 2026-11-12 edition: KT telecom history exhibition
            "1986년 국산 디지털 교환기 'TDX-1'이 상용화되면서 통신 환경은 크게 달라졌다",
            "국산 디지털 교환기 TDX를 주제로 한 몰입형 미디어 아트를 감상할 수 있다",
            "Korea's TDX digital telephone switching system, developed by ETRI",
        ]:
            self.assertFalse(keyword_match(text, KEYWORDS), text)

    def test_computing_tdx_matches(self):
        for text in [
            "Intel TDX is now generally available",
            "TDX guests boot under KVM",
            "TDX Connect brings GPUs into the trust domain",
            "구글 클라우드, 인텔 TDX 기반 인스턴스 출시",
            "インテルのTDXを利用",
        ]:
            self.assertTrue(keyword_match(text, KEYWORDS), text)


class TestSpanishPortuguese(unittest.TestCase):
    """Feeds with lang: es / pt use the keyword lists in feeds.yaml."""

    def match(self, text, lang):
        return keyword_match(text, keywords_for_language(KEYWORDS, LANGUAGE_KEYWORDS, lang), lang)

    def test_translated_terms_match(self):
        for lang, text in [
            ("es", "Microsoft amplía la computación confidencial en Azure"),
            ("es", "Los entornos de ejecución confiables llegan a la nube"),
            ("es", "Apple guarda las claves en un enclave seguro del chip"),
            ("pt", "Google lança computação confidencial para IA no Brasil"),
            ("pt", "Nova vulnerabilidade afeta o enclave SGX da Intel"),
        ]:
            self.assertTrue(self.match(text, lang), text)

    def test_acronyms_and_english_terms_still_match(self):
        self.assertTrue(self.match("Intel presenta TDX para centros de datos", "es"))
        self.assertTrue(self.match("A AMD anuncia confidential computing com SEV-SNP", "pt"))

    def test_bare_enclave_is_an_ordinary_word(self):
        for lang, text in [
            ("es", "Israel bombardea el enclave palestino de Gaza"),
            ("es", "Ceuta, el enclave español, refuerza su seguridad informática"),
            ("pt", "Cabinda, enclave angolano, recebe investimentos em tecnologia"),
        ]:
            self.assertFalse(self.match(text, lang), text)

    def test_english_feeds_unchanged(self):
        self.assertEqual(keywords_for_language(KEYWORDS, LANGUAGE_KEYWORDS, "en"), KEYWORDS)


class TestJapanese(unittest.TestCase):

    def ja(self, text):
        return keyword_match(text, keywords_for_language(KEYWORDS, LANGUAGE_KEYWORDS, "ja"), "ja")

    def test_acronyms_followed_by_japanese_match(self):
        for text in ["インテルのTDXを採用した", "AMD SEV-SNPに対応", "TEEで保護されたAI推論"]:
            self.assertTrue(self.ja(text), text)

    def test_full_width_acronyms_match(self):
        self.assertTrue(self.ja("ＴＤＸ対応のクラウド"))

    def test_japanese_terms_match_with_or_without_dots_and_spaces(self):
        for text in ["コンフィデンシャル・コンピューティングの導入",
                     "コンフィデンシャル コンピューティングの導入",
                     "コンフィデンシャルコンピューティングの導入",
                     "機密コンピューティングを提供", "信頼できる実行環境（TEE）",
                     "TEEを使った秘密計算サービスを開始", "ｺﾝﾌｨﾃﾞﾝｼｬﾙｺﾝﾋﾟｭｰﾃｨﾝｸﾞ"]:
            self.assertTrue(self.ja(text), text)

    def test_himitsu_keisan_needs_tee_or_member_context(self):
        for text in ["ハードウェアベースの秘密計算を提供",
                     "Acompany、秘密計算の新製品を発表",
                     "イーグリスが秘密計算エンジンを提供",
                     "エンクレーブ内で秘密計算を実行"]:
            self.assertTrue(self.ja(text), text)
        # MPC / secret-sharing news with no TEE in sight
        for text in ["ＺｅｎｍｕＴｅｃｈ[338A]：「話しかけるだけ」で専門知識がなくても"
                     "秘密計算を使える研究データ基盤を開発",
                     "レゾナックとZenmuTech、秘密計算活用で物性予測誤差を約78％減少",
                     "機密データを生かす「秘密計算」の可能性　暗号化したままクラウドで分析"]:
            self.assertFalse(self.ja(text), text)

    def test_bare_sgx_needs_context(self):
        self.assertTrue(self.ja("インテルSGXのエンクレーブ"))
        self.assertFalse(self.ja("シンガポール取引所（SGX）に上場"))
        self.assertFalse(self.ja("SGXの決算発表"))

    def test_unrelated_japanese_text_does_not_match(self):
        self.assertFalse(self.ja("新しいスマートフォンが発売された"))

    def test_english_boundaries_unchanged(self):
        self.assertFalse(keyword_match("STEEL prices rise", KEYWORDS))
        self.assertFalse(keyword_match("SGX_TOTAL counter", KEYWORDS))
        self.assertTrue(keyword_match("Intel TDX-based VMs", KEYWORDS))


class TestKorean(unittest.TestCase):

    def ko(self, text):
        return keyword_match(text, keywords_for_language(KEYWORDS, LANGUAGE_KEYWORDS, "ko"), "ko")

    def test_acronyms_followed_by_particles_match(self):
        for text in ["인텔은 SGX를 지원한다", "TDX와 SEV-SNP 기반", "TEE에서 실행되는 AI"]:
            self.assertTrue(self.ko(text), text)

    def test_korean_terms_match_with_or_without_spaces(self):
        for text in ["기밀 컴퓨팅을 도입", "기밀컴퓨팅 기술", "신뢰실행환경(TEE)",
                     "컨피덴셜 AI 서비스", "보안 엔클레이브에 저장"]:
            self.assertTrue(self.ko(text), text)

    def test_singapore_exchange_is_not_sgx(self):
        self.assertFalse(self.ko("싱가포르 거래소(SGX)에 상장"))
        self.assertFalse(self.ko("SGX 실적 발표"))
        self.assertTrue(self.ko("인텔 SGX 취약점"))

    def test_tdx_telephone_exchange_with_memory_nearby(self):
        text = ("국산 전전자교환기(TDX)와 메모리 반도체, 세계 최초 코드분할다중접속(CDMA) "
                "이동통신 상용화 등 국가 기술자립의 역사")
        self.assertFalse(keyword_match(text, KEYWORDS, "ko"))

    def test_crypto_terms_are_not_computing_context(self):
        # 가상자산 (crypto assets) and 암호화폐 (cryptocurrency) are not "virtual"
        # and "encryption": TDX Strategies is a crypto trading firm.
        text = ("가상자산 시장 유동성 감소가 비트코인 약세에 더 큰 영향을 미쳤다는 분석이다."
                "딕 로 TDX스트래티지스 설립자는 암호화폐 시장을 짚었다")
        self.assertFalse(keyword_match(text, KEYWORDS, "ko"))
        self.assertFalse(keyword_match("仮想通貨と暗号資産の市場でTDXストラテジーズが", KEYWORDS, "ja"))
        self.assertTrue(keyword_match("인텔 TDX 기반 가상머신", KEYWORDS, "ko"))

    def test_unrelated_korean_text_does_not_match(self):
        self.assertFalse(self.ko("새 스마트폰이 출시되었다"))


class TestMemberAliases(unittest.TestCase):

    MEMBERS = ["Intel Corporation", "Hewlett Packard Enterprise", "Fujitsu Limited",
               "Arm Limited"]

    def test_katakana_and_kanji_names(self):
        self.assertEqual(is_about_member("インテルが発表", self.MEMBERS), "Intel Corporation")
        self.assertEqual(is_about_member("富士通の秘密計算", self.MEMBERS), "Fujitsu Limited")
        self.assertEqual(is_about_member("ヒューレット パッカード エンタープライズ",
                                         self.MEMBERS), "Hewlett Packard Enterprise")

    def test_links_in_html_summaries_do_not_count(self):
        summary = '<a href="https://news.google.com/rss/articles/x">秘密計算の記事</a>'
        self.assertIsNone(is_about_member(summary, self.MEMBERS + ["Google LLC"]))

    def test_korean_names(self):
        self.assertEqual(is_about_member("인텔이 발표했다", self.MEMBERS), "Intel Corporation")
        self.assertEqual(is_about_member("휴렛팩커드엔터프라이즈", self.MEMBERS),
                         "Hewlett Packard Enterprise")

    def test_ambiguous_names_are_not_aliased(self):
        self.assertIsNone(is_about_member("ロボットアームの新製品", self.MEMBERS))
        self.assertIsNone(is_about_member("메타버스 플랫폼", self.MEMBERS + ["Meta Platforms, Inc."]))


if __name__ == "__main__":
    unittest.main()
