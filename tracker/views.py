from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, authenticate

from .models import Transaction, Category
from .forms import TransactionForm, CategoryForm


@login_required(login_url='/login/')
def dashboard(request):
    today = timezone.now()

    my_transactions = Transaction.objects.filter(
        date__month=today.month,
        date__year=today.year
    )

    total_income = my_transactions.filter(type='income').aggregate(t=Sum('amount'))['t'] or 0
    total_expense = my_transactions.filter(type='expense').aggregate(t=Sum('amount'))['t'] or 0
    balance = total_income - total_expense

    category_totals = (
        my_transactions
        .filter(type='expense')
        .values('category__name', 'category__icon')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    recent = Transaction.objects.all()[:6]

    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'category_totals': category_totals,
        'recent': recent,
        'month': today.strftime('%B %Y'),
    }
    return render(request, 'tracker/dashboard.html', context)

def transaction_list(request):
    transactions = Transaction.objects.all()

    filter_by = request.GET.get('filter', '')
    if filter_by in ['income', 'expense']:
        transactions = transactions.filter(type=filter_by)

    return render(request, 'tracker/transaction_list.html', {
        'transactions': transactions,
        'filter_by': filter_by,
    })


def transaction_add(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction added successfully!')
            return redirect('transaction_list')
    else:
        form = TransactionForm()

    return render(request, 'tracker/transaction_form.html', {
        'form': form,
        'title': 'Add Transaction',
        'btn_text': 'Save Transaction',
    })

def transaction_edit(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)

    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated!')
            return redirect('transaction_list')
    else:
        form = TransactionForm(instance=transaction)

    return render(request, 'tracker/transaction_form.html', {
        'form': form,
        'title': f'Edit: {transaction.title}',
        'btn_text': 'Update Transaction',
    })


def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)

    if request.method == 'POST':
        transaction.delete()
        messages.success(request, 'Transaction deleted.')
        return redirect('transaction_list')

    return render(request, 'tracker/transaction_delete.html', {
        'transaction': transaction
    })


def category_list(request):
    categories = Category.objects.all()
    return render(request, 'tracker/category_list.html', {
        'categories': categories
    })

def category_add(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added!')
            return redirect('category_list')
    else:
        form = CategoryForm()

    return render(request, 'tracker/category_form.html', {
        'form': form,
        'title': 'Add Category',
        'btn_text': 'Save Category',
    })


def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated!')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)

    return render(request, 'tracker/category_form.html', {
        'form': form,
        'title': f'Edit: {category.name}',
        'btn_text': 'Update Category',
    })

def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted.')
        return redirect('category_list')

    return render(request, 'tracker/category_delete.html', {
        'category': category
    })

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})