from django.shortcuts import render


 # views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Destination, Package, Booking ,UserProfile
from .forms import BookingForm, RegisterForm, LoginForm ,UserProfileForm
 




def home(request):
    """Home page showing all destinations"""
    destinations = Destination.objects.all()
    context = {
        'destinations': destinations,
        'page_title': 'Home'
    }
    return render(request, 'home.html', context)




def destination_details(request, id):
    """Destination details page with packages"""
    destination = get_object_or_404(Destination, id=id)
    packages = Package.objects.filter(destination=destination)
   
    context = {
        'destination': destination,
        'packages': packages,
        'page_title': destination.name
    }
    return render(request, 'details.html', context)




@login_required(login_url='tourism:login')
def book_package(request, id):
    """Book a package"""
    package = get_object_or_404(Package, id=id)
   
    if request.method == 'POST':
        form = BookingForm(request.POST)
       
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.package = package
            booking.save()
           
            messages.success(request, f'Package booked successfully! Booking ID: {booking.id}')
            return redirect('tourism:dashboard')
    else:
        form = BookingForm()
   
    context = {
        'form': form,
        'package': package,
        'page_title': 'Book Package'
    }
    return render(request, 'booking.html', context)




@login_required(login_url='tourism:login')
def dashboard(request):
    """User dashboard showing all bookings"""
    bookings = Booking.objects.filter(user=request.user)
   
    context = {
        'bookings': bookings,
        'page_title': 'My Dashboard'
    }
    return render(request, 'dashboard.html', context)




def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('tourism:home')
   
    if request.method == 'POST':
        form = RegisterForm(request.POST)
       
        if form.is_valid():
            try:
                user = form.save(commit=False)
                user.set_password(form.cleaned_data['password'])
                user.save()
               
                messages.success(request, 'Registration successful! Please login.')
                return redirect('tourism:login')
            except Exception as e:
                messages.error(request, f'Error during registration: {str(e)}')
    else:
        form = RegisterForm()
   
    context = {
        'form': form,
        'page_title': 'Register'
    }
    return render(request, 'register.html', context)




def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('tourism:home')
   
    if request.method == 'POST':
        form = LoginForm(request.POST)
       
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
           
            user = authenticate(request, username=username, password=password)
           
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome {user.username}!')
                return redirect('tourism:home')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
   
    context = {
        'form': form,
        'page_title': 'Login'
    }
    return render(request, 'login.html', context)




def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('tourism:home')




def contact_view(request):
    """Contact page"""
    context = {
        'page_title': 'Contact Us'
    }
    return render(request, 'contact.html', context)






@login_required(login_url='tourism:login')
def profile_view(request):
    """User profile view"""
    # Get or create user profile
    profile, created = UserProfile.objects.get_or_create(user=request.user)
   
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
       
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('tourism:profile')
    else:
        form = UserProfileForm(instance=profile)
   
    context = {
        'form': form,
        'profile': profile,
        'page_title': 'My Profile'
    }
    return render(request, 'profile.html', context)


#  api_views.py




from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Destination, Package, Booking
from .serializer import DestinationSerializer, PackageSerializer, BookingSerializer




@api_view(['GET'])
def destination_api(request):
    """Get all destinations - API endpoint"""
    destinations = Destination.objects.all()
    serializer = DestinationSerializer(destinations, many=True)
   
    return Response({
        'success': True,
        'data': serializer.data,
        'count': len(serializer.data)
    })




@api_view(['GET'])
def destination_detail_api(request, id):
    """Get specific destination - API endpoint"""
    try:
        destination = Destination.objects.get(id=id)
        serializer = DestinationSerializer(destination)
       
        return Response({
            'success': True,
            'data': serializer.data
        })
    except Destination.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Destination not found'
        }, status=status.HTTP_404_NOT_FOUND)




@api_view(['GET'])
def package_api(request):
    """Get all packages - API endpoint"""
    destination_id = request.query_params.get('destination_id', None)
   
    if destination_id:
        packages = Package.objects.filter(destination_id=destination_id)
    else:
        packages = Package.objects.all()
   
    serializer = PackageSerializer(packages, many=True)
   
    return Response({
        'success': True,
        'data': serializer.data,
        'count': len(serializer.data)
    })




@api_view(['GET'])
def booking_api(request):
    """Get user bookings - API endpoint"""
    if not request.user.is_authenticated:
        return Response({
            'success': False,
            'message': 'Authentication required'
        }, status=status.HTTP_401_UNAUTHORIZED)
   
    bookings = Booking.objects.filter(user=request.user)
    serializer = BookingSerializer(bookings, many=True)
   
    return Response({
        'success': True,
        'data': serializer.data,
        'count': len(serializer.data)
    })




@api_view(['GET'])
def api_stats(request):
    """Get API statistics - API endpoint"""
    stats = {
        'total_destinations': Destination.objects.count(),
        'total_packages': Package.objects.count(),
        'total_bookings': Booking.objects.count(),
        'pending_bookings': Booking.objects.filter(status='pending').count(),
        'confirmed_bookings': Booking.objects.filter(status='confirmed').count(),
    }
   
    return Response({
        'success': True,
        'data': stats
    })



# Create your views here.
