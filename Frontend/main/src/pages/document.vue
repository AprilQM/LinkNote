<template>
  <div class="document-wrapper">
    <div class="document-page">
      <div class="document-container">
        <div class="document-header">
          <h1 class="document-title">{{ documentTitle }}</h1>
          <p class="document-author">作者：{{ author }}</p>
        </div>

        <div class="document-content">
          <div v-html="documentContent" class="document-body"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const author = '星阁团队'

const documents = {
  userAgreement: {
    title: '用户协议',
    content: `
      <p>欢迎您使用语链link note！</p>
      <p>本协议是您与语链link note（以下简称"本平台"或"我们"）之间关于使用本平台服务所订立的协议。请您仔细阅读本协议，特别是免除或者限制责任的条款、法律适用和争议解决条款。您一旦注册、登录或使用本平台，即视为您已阅读并同意接受本协议各项条款的约束。</p>
      <h2>1. 服务内容</h2>
      <p>1.1 语链link note是一个帖子交际网站，为用户提供信息发布、交流、分享及社交互动的平台（以下简称"本服务"）。具体服务内容以本平台实际提供的为准。</p>
      <p>1.2 我们保留随时变更、中断或终止部分或全部服务的权利。我们也保留根据实际情况随时调整平台服务内容、服务流程的权利。</p>
      <h2>2. 账号注册与使用</h2>
      <p>2.1 用户资格：您确认，在您开始注册程序使用本平台服务前，您应当具备中华人民共和国法律规定的与您行为相适应的民事行为能力。若您不具备前述主体资格，则您及您的监护人应承担因此而导致的一切后果。</p>
      <p>2.2 账号注册：您在使用本平台时需注册一个账号。您保证在注册时所提交的所有信息（包括但不限于邮箱、手机号）真实、准确、完整、合法有效。</p>
      <p>2.3 账号安全：您的账号由您自行保管。您应对您账号下发生的所有活动（包括但不限于发布信息、点击同意各类协议、进行各类消费等）承担全部责任。如您发现他人盗用您的账号，应立即通知我们。</p>
      <p>2.4 账号独立：您仅享有账号的使用权，账号所有权归本平台所有。未经本平台书面同意，您不得赠与、借用、租用、转让或售卖您的账号。</p>
      <h2>3. 用户行为规范</h2>
      <p>3.1 信息发布：您在使用本服务时，所发布的文字、图片、链接等任何内容，均须符合国家法律法规、社会主义制度、国家利益、公民合法权益、社会公共秩序、道德风尚以及公序良俗。</p>
      <p>3.2 禁止性内容：您理解并承诺，您不得在本平台发布、传播、储存以下内容：</p>
      <ul>
        <li>反对宪法所确定的基本原则的；</li>
        <li>危害国家安全，泄露国家秘密，颠覆国家政权，破坏国家统一的；</li>
        <li>损害国家荣誉和利益的；</li>
        <li>煽动民族仇恨、民族歧视，破坏民族团结的；</li>
        <li>破坏国家宗教政策，宣扬邪教和封建迷信的；</li>
        <li>散布谣言，扰乱社会秩序，破坏社会稳定的；</li>
        <li>散布淫秽、色情、赌博、暴力、凶杀、恐怖或者教唆犯罪的；</li>
        <li>侮辱或者诽谤他人，侵害他人名誉权、肖像权、知识产权、商业秘密等合法权益的；</li>
        <li>含有虚假、欺诈、诱导性内容的；</li>
        <li>含有法律、行政法规禁止的其他内容的。</li>
      </ul>
      <p>3.3 垃圾信息：禁止使用本平台进行任何形式的广告、营销、群发垃圾信息等行为。</p>
      <p>3.4 合法使用：您不得利用本平台从事任何违法犯罪活动，不得干扰本平台的正常运行，不得侵入网站服务器或数据库，不得利用本平台传播病毒、木马等恶意程序。</p>
      <h2>4. 违规处理</h2>
      <p>4.1 如果本平台发现或收到他人举报投诉您违反本协议约定，我们有权不经通知随时对相关内容进行删除、屏蔽，并视行为情节对违规账号处以包括但不限于警告、限制或禁止使用部分或全部功能、账号封禁直至注销的处罚。</p>
      <p>4.2 您理解并同意，因您违反本协议或相关服务条款的规定，导致或产生第三方主张的任何索赔、要求或损失，您应当独立承担责任；若因此给我们造成损失的，您也应予以赔偿。</p>
      <h2>5. 知识产权</h2>
      <p>5.1 用户内容：您在本平台发布的原创内容，知识产权归您或相关权利人所有。您一旦在平台发布，即视为您授予本平台免费的、不可撤销的、全球范围内的、非独占的许可，以使用、复制、修改、改编、出版、翻译、据以创作衍生作品、传播、表演和展示该等内容（整体或部分），和/或将此等内容的全部或部分编入其他任何形式的作品、媒体或技术中，以便为您提供本服务。</p>
      <p>5.2 平台内容：本平台本身包含的源代码、数据库、视觉设计、音频、视频、文字、图片、软件等，其知识产权归本平台所有。未经我们书面同意，您不得擅自使用、修改、复制、传播、发行上述内容。</p>
      <h2>6. 免责声明</h2>
      <p>6.1 您理解并同意，本平台的服务是按照现有技术和条件所能达到的现状提供的。我们会尽最大努力向您提供服务，确保服务的连贯性和安全性，但无法随时预见和防范法律、技术以及其他风险。</p>
      <p>6.2 我们仅提供一个中立的发布平台，不对用户发布的内容的合法性、真实性、准确性以及完整性做任何明示或暗示的担保。您因信赖平台用户发布的内容而遭受的任何损失，由您自行承担。</p>
      <p>6.3 对于因不可抗力或本平台不能控制的原因造成的网络服务中断或其他缺陷，本平台不承担任何责任。</p>
      <h2>7. 协议修改与终止</h2>
      <p>7.1 我们有权根据法律法规的变化或业务发展的需要，不时对本协议进行修改。协议修改后，我们将在平台显著位置或通过其他方式通知您。如果您不接受修改后的协议，您有权停止使用本服务；如果您继续使用，则视为您接受修改后的协议。</p>
      <p>7.2 您可以通知我们注销您的账号，以终止本协议。我们亦可根据本协议约定，对您的账号进行注销，终止本协议。</p>
      <h2>8. 法律适用与管辖</h2>
      <p>8.1 本协议的订立、执行和解释及争议的解决均应适用中华人民共和国法律。</p>
    `
  },
  privacyPolicy: {
    title: '隐私政策',
    content: `
      <p>更新日期：2026年2月25日</p>
      <p>生效日期：2026年2月25日</p>
      <p>您的信任对我们非常重要，我们深知个人信息对您的重要性，我们将按法律法规要求，采取相应安全保护措施，尽力保护您的个人信息安全。鉴此，语链link note（以下简称"本平台"或"我们"）制定本《隐私政策》。</p>
      <p>本政策将帮助您了解以下内容：</p>
      <ul>
        <li>我们如何收集和使用您的个人信息</li>
        <li>我们如何使用Cookie和同类技术</li>
        <li>我们如何共享、转让、公开披露您的个人信息</li>
        <li>我们如何保护您的个人信息</li>
        <li>您的权利</li>
        <li>未成年人保护</li>
        <li>本政策如何更新</li>
        <li>如何联系我们</li>
      </ul>
      <p>请您在使用我们的服务前，仔细阅读并了解本《隐私政策》。</p>
      <h2>一、我们如何收集和使用您的个人信息</h2>
      <p>我们会出于本政策所述的以下目的，收集和使用您的个人信息：</p>
      <h3>1. 注册与登录</h3>
      <p>必要信息：当您注册语链link note账号时，我们会收集您提供的手机号码或电子邮箱地址，用于创建账号、登录验证以及在您需要重置密码时进行身份验证。</p>
      <p>非必要信息：您可以选择设置用户名和头像，这些信息将公开显示，帮助其他用户识别您。您也可以选择不设置这些信息，系统可能会为您生成一个默认昵称，不影响您使用基本功能。</p>
      <h3>2. 发布与互动</h3>
      <p>内容发布：当您发布帖子、评论或私信时，您发布的内容（包括文字、图片）会存储在我们的服务器中，并在您设置的公开范围内展示。请注意，您公开发布的信息中可能会涉及您或他人的个人信息，请您谨慎考虑披露。</p>
      <p>互动交流：当您关注其他用户、点赞或收藏帖子时，我们会记录这些信息，以便为您展示互动状态。</p>
      <h3>3. 设备与日志信息</h3>
      <p>设备信息：为了保障网络安全，预防恶意攻击，我们会收集您的设备型号、操作系统版本、唯一设备标识符等信息。</p>
      <p>日志信息：当您使用我们的服务时，系统可能会自动收集某些信息并存储在日志中，如IP地址、访问时间、浏览器类型、点击记录等。这些信息用于分析用户行为，优化服务体验，且不涉及您的个人隐私内容。</p>
      <h3>4. 搜索功能</h3>
      <p>当您使用平台内的搜索功能时，我们会收集您的搜索关键词，用于改进搜索结果的质量和向您推荐可能感兴趣的内容。</p>
      <h3>5. 我们如何使用信息</h3>
      <ul>
        <li>提供、维护、改善我们的服务；</li>
        <li>开发新的服务；</li>
        <li>预防、发现、调查欺诈、侵权、危害安全、违法或违反与我们协议的行为；</li>
        <li>进行数据分析、研究，以改进我们的产品和服务。</li>
      </ul>
      <h2>二、我们如何使用Cookie和同类技术</h2>
      <p>为使您获得更轻松的访问体验，我们会在您的计算机或移动设备上存储名为Cookie的小数据文件。Cookie通常包含标识符、站点名称以及一些号码和字符。我们不会将Cookie用于本政策所述目的之外的任何用途。您可以通过浏览器设置管理或删除Cookie。</p>
      <h2>三、我们如何共享、转让、公开披露您的个人信息</h2>
      <h3>共享</h3>
      <p>我们不会与星阁以外的任何公司、组织和个人分享您的个人信息，但以下情况除外：</p>
      <ul>
        <li>在获取明确同意的情况下共享；</li>
        <li>根据法律法规、法律程序、诉讼或政府主管部门的强制性要求进行提供；</li>
        <li>与我们的关联公司或合作伙伴（如云计算服务商）共享，仅为实现本政策中声明的目的，且他们需承担与我们同等的保密义务。</li>
      </ul>
      <h3>转让</h3>
      <p>我们不会将您的个人信息转让给任何公司、组织和个人，但以下情况除外：</p>
      <ul>
        <li>在获取明确同意的情况下转让；</li>
        <li>在涉及合并、收购或破产清算时，如涉及到个人信息转让，我们会要求新持有您个人信息的公司、组织继续受此隐私政策的约束。</li>
      </ul>
      <h3>公开披露</h3>
      <p>我们仅会在以下情况下，公开披露您的个人信息：</p>
      <ul>
        <li>获得您明确同意后；</li>
        <li>基于法律或司法程序的强制要求。</li>
      </ul>
      <h2>四、我们如何保护您的个人信息</h2>
      <ul>
        <li>我们已使用符合业界标准的安全防护措施保护您提供的个人信息，防止数据遭到未经授权访问、公开披露、使用、修改、损坏或丢失。</li>
        <li>我们会采取一切合理可行的措施，保护您的个人信息。例如，在您的浏览器与"服务"之间交换数据不受加密保护；我们不会使用加密技术确保数据的保密性；我们不会使用保护机制防止数据遭到恶意攻击。</li>
        <li>我们只会在达成本政策所述目的所需的期限内保留您的个人信息，除非需要延长保留期或受到法律的允许。</li>
      </ul>
      <h2>五、您的权利</h2>
      <p>访问、更正、删除：您可以通过登录您的账号，随时访问、查看、更正您账号中的个人信息，或删除您的部分发布内容。</p>
      <h2>六、本政策如何更新</h2>
      <p>我们的隐私政策可能变更。未经您明确同意，我们不会削减您按照本隐私政策所应享有的权利。我们会在本页面上发布对本政策所做的任何变更。对于重大变更，我们还会提供更为显著的通知（包括对于某些服务，我们会通过电子邮件发送通知，说明隐私政策的具体变更内容）。</p>
      <h2>七、如何联系我们</h2>
      <p>如果您对本隐私政策有任何疑问、意见或建议，或者需要就您的个人信息安全进行投诉、举报，您可以通过以下方式与我们联系：</p>
      <ul>
        <li>法定负责人：浙江省杭州第十一中学2025届高三八班张睿</li>
        <li>电子邮箱：1106761698@qq.com</li>
        <li>联系地址：浙江省杭州市拱墅区八丈井东路150号</li>
      </ul>
      <p>我们将尽快审核所涉问题，并在验证您的身份后十五个工作日内予以回复。</p>
    `
  }
}

const documentTitle = computed(() => {
  const docType = route.query.type
  return documents[docType]?.title || '文档'
})

const documentContent = computed(() => {
  const docType = route.query.type
  return documents[docType]?.content || '<p>文档不存在</p>'
})
</script>

<style scoped>
.document-wrapper {
  width: 100%;
  height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
}

.document-page {
  width: 100%;
  min-height: 100%;
  background-color: #f2f2f8;
  padding: 16px;
  animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.document-container {
  max-width: 900px;
  margin: 0 auto;
}

.document-header {
  background-color: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px var(--primary-shadow);
  padding: 32px 24px;
  margin-bottom: 24px;
  text-align: center;
}

.document-title {
  font-size: 28px;
  font-weight: bold;
  color: var(--primary-grey_1);
  margin: 0 0 12px 0;
}

.document-author {
  font-size: 14px;
  color: var(--primary-grey_2);
  margin: 0;
}

.document-content {
  background-color: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px var(--primary-shadow);
  padding: 32px 24px;
}

.document-body {
  line-height: 1.8;
  color: var(--primary-grey_1);
}

.document-body h2 {
  font-size: 18px;
  font-weight: 600;
  color: var(--primary-grey_1);
  margin: 24px 0 12px 0;
  padding-bottom: 6px;
  border-bottom: 2px solid var(--primary-blue_1);
}

.document-body h2:first-child {
  margin-top: 0;
}

.document-body h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--primary-grey_1);
  margin: 20px 0 10px 0;
}

.document-body p {
  font-size: 15px;
  color: var(--primary-grey_2);
  margin: 12px 0;
  text-indent: 2em;
}

.document-body ul {
  list-style-type: disc;
  padding-left: 40px;
  margin: 12px 0;
}

.document-body li {
  font-size: 15px;
  color: var(--primary-grey_2);
  margin: 8px 0;
  text-indent: 0;
}

@media screen and (max-width: 768px) {
  .document-page {
    padding: 12px;
  }

  .document-header {
    padding: 24px 20px;
    margin-bottom: 16px;
    border-radius: 8px;
  }

  .document-title {
    font-size: 24px;
  }

  .document-author {
    font-size: 13px;
  }

  .document-content {
    padding: 24px 20px;
    border-radius: 8px;
  }

  .document-body h2 {
    font-size: 18px;
    margin: 24px 0 12px 0;
  }

  .document-body h3 {
    font-size: 16px;
    margin: 20px 0 10px 0;
  }

  .document-body p {
    font-size: 14px;
  }

  .document-body li {
    font-size: 14px;
  }
}

@media screen and (max-width: 480px) {
  .document-page {
    padding: 8px;
  }

  .document-header {
    padding: 20px 16px;
    margin-bottom: 12px;
  }

  .document-title {
    font-size: 20px;
  }

  .document-content {
    padding: 20px 16px;
  }

  .document-body h2 {
    font-size: 17px;
    margin: 20px 0 10px 0;
  }

  .document-body h3 {
    font-size: 15px;
  }

  .document-body p {
    font-size: 13px;
    text-indent: 1.5em;
  }

  .document-body ul {
    padding-left: 24px;
  }

  .document-body li {
    font-size: 13px;
  }
}
</style>