# Engineering Case Studies

Selected academic engineering work by Daniel Lubiejewski. Each case study distinguishes implemented features, documented evidence and limitations.

## 4Learn

![4Learn application architecture](https://raw.githubusercontent.com/lubiejewskidaniel/RT2Pro-4Learn/main/architecture.svg)

### Problem and my contribution

Adults with varying digital confidence need learning experiences that are usable without unnecessary barriers. As team leader in a three-person MSc project, I coordinated the Shared Application Foundation: common navigation, routing, accessibility preferences, consent-aware storage and supporting verification evidence.

### Engineering decisions

- A framework-free HTML, CSS and JavaScript application with ES modules supported parallel development within the assignment constraints.
- Hash-based routing allowed static hosting without backend routing.
- Learning features shared a foundation for styling, preferences and navigation; optional local browser persistence remained a user-controlled choice.

### Evidence and limitations

The project documents 61 Shared Foundation test cases before integration and 100/100 Lighthouse accessibility scores on four individually tested pages before integration. These results do not establish complete WCAG 2.2 AA conformance. Broader accessibility testing and integrated regression evaluation remain distinct responsibilities.

**Evidence:** [Architecture and project documentation](https://github.com/lubiejewskidaniel/RT2Pro-4Learn#application-architecture) · [Testing and evaluation](https://github.com/lubiejewskidaniel/RT2Pro-4Learn#testing-and-evaluation) · [Live application](https://lubiejewskidaniel.github.io/RT2Pro/)

## Community Pharmacies Online Ordering Platform

![CPOOP application architecture](https://raw.githubusercontent.com/lubiejewskidaniel/CPOOP/main/architecture.svg)

### Problem and implementation

The academic prototype connects geographic pharmacy discovery with shopping and order creation. Stock quantities may change between browsing and checkout, so the checkout workflow must check the current inventory rather than rely solely on the basket display.

### Engineering decisions

- Next.js and React provide the application interface; Leaflet supports map-based discovery.
- Firebase Authentication and Cloud Firestore provide identity and persistence.
- Checkout uses a Firestore transaction to re-read stock and combine order creation with stock updates.
- Separate role-specific views demonstrate distinct workflows for users and administrators; authorisation must also be enforced at a trusted boundary.

### Evidence and limitations

The source includes transactional checkout and architecture documentation. Concurrency, access rules and trusted price/quantity validation require independent verification before production use. This is not a live pharmacy dispensing service; no clinical or commercial readiness or independent security audit is claimed.

![Transactional checkout workflow](https://raw.githubusercontent.com/lubiejewskidaniel/CPOOP/main/workflow.svg)

**Evidence:** [System architecture](https://github.com/lubiejewskidaniel/CPOOP#system-architecture) · [Transactional checkout](https://github.com/lubiejewskidaniel/CPOOP#transactional-checkout) · [Repository](https://github.com/lubiejewskidaniel/CPOOP)

## More case studies

- [Dual-Layer Vault — controlled disclosure research](https://codeconsultingstudio.com/work/dual-layer-vault)
- [PLMS — industry project](https://codeconsultingstudio.com/work/plms)
- [TakBlisko — product development](https://codeconsultingstudio.com/work/takblisko)

[Return to profile](https://github.com/lubiejewskidaniel)
