<template>
  <div class="shipping-page">
    <div class="container py-4">
      <h1 class="page-title">Shipping Information</h1>
      
      <div class="content-section">
        <div class="card">
          <h2>Shipping Methods & Delivery Times</h2>
          <p>We offer reliable shipping services to ensure your books arrive safely and promptly.</p>
          
          <div class="info-block">
            <h3>Standard Shipping</h3>
            <ul>
              <li><strong>Croatia:</strong> 2-4 business days</li>
              <li><strong>European Union:</strong> 5-10 business days</li>
              <li><strong>International:</strong> 10-21 business days</li>
            </ul>
          </div>

          <div class="info-block">
            <h3>Express Shipping (Optional)</h3>
            <ul>
              <li><strong>Croatia:</strong> 1-2 business days</li>
              <li><strong>European Union:</strong> 2-5 business days</li>
            </ul>
            <p class="note">Express shipping is available for select destinations. Additional fees apply.</p>
          </div>
        </div>

        <div class="card">
          <h2>Shipping Costs</h2>
          
          <div class="info-block">
            <h3>Free Shipping</h3>
            <p>Enjoy <strong>FREE standard shipping</strong> on all orders over <strong>€50</strong> within Croatia and the European Union.</p>
          </div>

          <div class="info-block">
            <h3>Standard Rates</h3>
            <ul>
              <li><strong>Croatia:</strong> €3.99</li>
              <li><strong>European Union:</strong> €7.99</li>
              <li><strong>International:</strong> €12.99</li>
            </ul>
          </div>

          <div class="info-block">
            <h3>Express Rates</h3>
            <ul>
              <li><strong>Croatia:</strong> €8.99</li>
              <li><strong>European Union:</strong> €15.99</li>
            </ul>
          </div>
        </div>

        <div class="card">
          <h2>Order Processing</h2>
          <p>Orders are typically processed within 1-2 business days (Monday-Friday, excluding holidays).</p>
          
          <div class="info-block">
            <h3>Order Tracking</h3>
            <p>Once your order ships, you'll receive a confirmation email with:</p>
            <ul>
              <li>Order number and summary</li>
              <li>Tracking number</li>
              <li>Estimated delivery date</li>
            </ul>
            <p>You can track your order status anytime by visiting the <router-link to="/orders">Order History</router-link> page.</p>
          </div>

          <div class="info-block">
            <h3>Payment Verification</h3>
            <p>For bank transfer payments, your order will be processed once payment is verified by our team. This typically takes 1-3 business days after we receive your transfer.</p>
          </div>
        </div>

        <div class="card">
          <h2>Shipping Restrictions</h2>
          
          <div class="info-block">
            <h3>Delivery Address</h3>
            <p>We ship to:</p>
            <ul>
              <li>Residential and business addresses</li>
              <li>P.O. boxes (domestic only)</li>
            </ul>
            <p class="note">Please ensure your shipping address is complete and accurate to avoid delivery delays.</p>
          </div>

          <div class="info-block">
            <h3>Customs & Import Duties</h3>
            <p>For international orders outside the EU, customers are responsible for any customs duties, taxes, or fees imposed by their country. These charges are not included in your order total.</p>
          </div>
        </div>

        <div class="card">
          <h2>Packaging</h2>
          <p>All books are carefully packaged to ensure they arrive in excellent condition:</p>
          <ul>
            <li>Protective bubble wrap or cardboard for hardcover books</li>
            <li>Moisture-resistant packaging</li>
            <li>Eco-friendly materials whenever possible</li>
          </ul>
        </div>

        <div class="card contact-card">
          <h2>Need Help?</h2>
          <p>If you have questions about shipping or need assistance with your order, please contact us:</p>
          <div class="contact-info">
            <p><strong>Email:</strong> <a href="mailto:info@sciombooks.ai">info@sciombooks.ai</a></p>
            <p><strong>Address:</strong> SCIOM d.o.o., Fruškogorska 5, HR-31000 Osijek, Croatia</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
// No special logic needed for this page
</script>

<style lang="scss" scoped>
@import '../assets/styles/variables.scss';

.shipping-page {
  min-height: 60vh;
}

.page-title {
  font-size: 2.5rem;
  color: $text-color;
  margin-bottom: $spacing-lg;
  text-align: center;

  @media (max-width: $breakpoint-mobile) {
    font-size: 2rem;
  }
}

.content-section {
  max-width: 900px;
  margin: 0 auto;
}

.card {
  padding: $spacing-lg;
  margin-bottom: $spacing-lg;

  h2 {
    font-size: 1.75rem;
    color: $text-color;
    margin-bottom: $spacing-md;
    padding-bottom: $spacing-sm;
    border-bottom: 2px solid $primary-color;
  }

  h3 {
    font-size: 1.25rem;
    color: $text-color;
    margin-top: $spacing-md;
    margin-bottom: $spacing-sm;
  }

  p {
    color: $text-light;
    line-height: 1.8;
    margin-bottom: $spacing-sm;
  }

  ul {
    margin: $spacing-sm 0;
    padding-left: $spacing-lg;

    li {
      color: $text-light;
      line-height: 1.8;
      margin-bottom: $spacing-xs;
    }
  }

  a {
    color: $primary-color;
    text-decoration: none;

    &:hover {
      text-decoration: underline;
    }
  }
}

.info-block {
  margin-bottom: $spacing-lg;

  &:last-child {
    margin-bottom: 0;
  }
}

.note {
  font-size: $font-size-small;
  color: $text-muted;
  font-style: italic;
  margin-top: $spacing-xs;
}

.contact-card {
  background: linear-gradient(135deg, rgba($primary-color, 0.05) 0%, rgba($primary-color, 0.1) 100%);
  border-left: 4px solid $primary-color;
}

.contact-info {
  margin-top: $spacing-md;
  padding: $spacing-md;
  background: white;
  border-radius: $border-radius;

  p {
    margin-bottom: $spacing-xs;

    strong {
      color: $text-color;
    }
  }
}
</style>
